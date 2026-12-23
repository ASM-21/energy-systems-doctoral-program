"""Build and validate the state-year residential electricity panel.

Two sources produce the *same* schema:

* ``public``: EIA Open Data API v2 ``electricity/retail-sales`` records
  (Form EIA-861 based state totals), parsed from the raw JSON pages that
  ``acquire.py`` caches. No network access happens in this module.
* ``synthetic``: a deterministic, clearly labelled teaching panel with a
  known data-generating process, used by tests, CI and any run without a
  cached public extract.

Missing source values stay missing. They are never coded as zero.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

# 50 states plus the District of Columbia. EIA's retail-sales route also
# returns "US" and census-division aggregates (NEW, MAT, ENC, ...); those are
# sums of states and must not enter a state-level panel as extra units.
STATE_CODES: tuple[str, ...] = (
    "AK", "AL", "AR", "AZ", "CA", "CO", "CT", "DC", "DE", "FL", "GA", "HI",
    "IA", "ID", "IL", "IN", "KS", "KY", "LA", "MA", "MD", "ME", "MI", "MN",
    "MO", "MS", "MT", "NC", "ND", "NE", "NH", "NJ", "NM", "NV", "NY", "OH",
    "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VA", "VT", "WA",
    "WI", "WV", "WY",
)

# Units EIA documents for each retail-sales data column. The parser refuses
# records whose declared units differ, so a silent unit change cannot pass.
# The live API spells them "million kilowatthours" and "cents per
# kilowatthour"; EIA's documentation sometimes writes "kilowatt hours" or
# "kilowatt-hour". Units are compared after normalize_units(), so spacing,
# hyphens and case do not matter but a real change of unit still fails.
EXPECTED_UNITS = {
    "customers": "number of customers",
    "price": "cents per kilowatthour",
    "revenue": "million dollars",
    "sales": "million kilowatthours",
}


def normalize_units(text: str) -> str:
    """Lower-case a unit string and drop spaces and hyphens for comparison."""
    return re.sub(r"[\s\-]+", "", str(text).lower())

PANEL_COLUMNS = [
    "state",
    "year",
    "customers",
    "sales_mwh",
    "revenue_million_usd",
    "price_cents_per_kwh",
    "kwh_per_customer",
    "log_kwh_per_customer",
    "log_price",
    "revenue_identity_gap",
    "source",
]

REVENUE_GAP_TOLERANCE = 0.01  # 1 percent; EIA price is revenue / sales


def _to_float(value) -> float:
    """Convert an API value to float, keeping blanks and nulls as NaN."""
    if value is None:
        return float("nan")
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(",", "")
    if text in {"", "NA", "NM", "W", "--", "."}:
        return float("nan")
    return float(text)


def load_raw_pages(raw_dir: Path) -> list[dict]:
    """Read every cached API page (``page_*.json``) and return its records."""
    pages = sorted(Path(raw_dir).glob("page_*.json"))
    if not pages:
        raise FileNotFoundError(f"No cached EIA pages (page_*.json) in {raw_dir}")
    records: list[dict] = []
    for page in pages:
        payload = json.loads(page.read_text(encoding="utf-8"))
        try:
            records.extend(payload["response"]["data"])
        except (KeyError, TypeError) as exc:
            raise ValueError(f"{page} is not an EIA API v2 data response") from exc
    return records


def parse_retail_sales(records: Iterable[dict], sector: str = "RES") -> pd.DataFrame:
    """Turn EIA API v2 retail-sales records into the tidy state-year panel.

    Keeps only the requested sector and the 51 state-level units, checks the
    declared units, converts to the panel's units, and rejects duplicate
    state-year keys instead of silently averaging them.
    """
    rows = []
    for rec in records:
        if rec.get("sectorid") != sector:
            continue
        state = rec.get("stateid")
        if state not in STATE_CODES:
            continue
        for field, unit in EXPECTED_UNITS.items():
            declared = rec.get(f"{field}-units")
            if declared is not None and normalize_units(declared) != normalize_units(unit):
                raise ValueError(
                    f"{state} {rec.get('period')}: {field} declared in '{declared}', expected '{unit}'"
                )
        rows.append(
            {
                "state": state,
                "year": int(str(rec["period"])[:4]),
                "customers": _to_float(rec.get("customers")),
                "sales_million_kwh": _to_float(rec.get("sales")),
                "revenue_million_usd": _to_float(rec.get("revenue")),
                "price_cents_per_kwh": _to_float(rec.get("price")),
            }
        )
    if not rows:
        raise ValueError(f"No state-level records for sector {sector!r}")
    frame = pd.DataFrame(rows)
    dupes = frame.duplicated(["state", "year"], keep=False)
    if dupes.any():
        keys = frame.loc[dupes, ["state", "year"]].drop_duplicates().values.tolist()
        raise ValueError(f"Duplicate state-year keys in source: {keys[:5]}")
    frame["sales_mwh"] = frame.pop("sales_million_kwh") * 1000.0
    return finalize_panel(frame, source="eia_api_v2")


def finalize_panel(frame: pd.DataFrame, source: str) -> pd.DataFrame:
    """Derive analysis variables and the revenue identity check."""
    out = frame.copy()
    bad = (out[["customers", "sales_mwh", "revenue_million_usd", "price_cents_per_kwh"]] <= 0).any(axis=1)
    if bad.any():
        raise ValueError(f"Non-positive values in {int(bad.sum())} rows; inspect the source")
    out["kwh_per_customer"] = out["sales_mwh"] * 1000.0 / out["customers"]
    out["log_kwh_per_customer"] = np.log(out["kwh_per_customer"])
    out["log_price"] = np.log(out["price_cents_per_kwh"])
    implied_revenue = out["price_cents_per_kwh"] / 100.0 * out["sales_mwh"] * 1000.0 / 1e6
    out["revenue_identity_gap"] = (out["revenue_million_usd"] - implied_revenue) / out["revenue_million_usd"]
    out["source"] = source
    return out[PANEL_COLUMNS].sort_values(["state", "year"]).reset_index(drop=True)


def audit_panel(panel: pd.DataFrame) -> dict:
    """Coverage, missingness and identity checks reported before any model."""
    years = sorted(panel["year"].unique().tolist())
    units = sorted(panel["state"].unique().tolist())
    counts = panel.groupby("state")["year"].nunique()
    gap = panel["revenue_identity_gap"].abs()
    return {
        "source": sorted(panel["source"].unique().tolist()),
        "n_rows": int(len(panel)),
        "n_units": len(units),
        "first_year": int(years[0]),
        "last_year": int(years[-1]),
        "balanced": bool((counts == len(years)).all()),
        "units_with_gaps": sorted(counts[counts < len(years)].index.tolist()),
        "missing_by_column": {c: int(panel[c].isna().sum()) for c in PANEL_COLUMNS},
        "duplicate_keys": int(panel.duplicated(["state", "year"]).sum()),
        "max_abs_revenue_identity_gap": float(gap.max()),
        "rows_failing_revenue_identity": int((gap > REVENUE_GAP_TOLERANCE).sum()),
    }


# ---------------------------------------------------------------------------
# Synthetic fallback
# ---------------------------------------------------------------------------

TRUE_ELASTICITY = -0.15  # causal effect of log price on log use in the synthetic world


def generate_synthetic_panel(seed: int = 20261130, first_year: int = 2001,
                             last_year: int = 2023, n_units: int = 51) -> pd.DataFrame:
    """Deterministic synthetic state-year panel with a known causal elasticity.

    The data-generating process deliberately builds in the problems the lab
    teaches. A time-invariant unit trait (electric-heating share) lowers price
    and raises use, so the cross-sectional association is far more negative
    than the causal elasticity. Prices also respond to contemporaneous demand
    shocks (fixed-cost recovery), so even two-way fixed effects stay biased.
    Units are labelled S01..S51 so nobody can mistake them for real states.
    """
    rng = np.random.default_rng(seed)
    years = np.arange(first_year, last_year + 1)
    t = years - first_year
    n_t = len(years)

    heat_share = rng.uniform(0.10, 0.70, n_units)          # electric-heating share
    supply_cost = rng.normal(0.0, 0.20, n_units)           # generation-cost level
    climate = rng.normal(0.0, 1.0, n_units)                 # cooling-load index
    customers_base = np.exp(rng.normal(14.2, 1.0, n_units))  # residential accounts

    # Nominal year effects: inflation drift plus a fuel-price bump around 2008.
    year_price = 0.022 * t + 0.06 * np.exp(-0.5 * ((years - 2008) / 1.5) ** 2)
    year_demand = -0.004 * t                                  # efficiency drift

    def ar1(rho: float, sd: float) -> np.ndarray:
        shocks = rng.normal(0.0, sd, (n_units, n_t))
        out = np.zeros_like(shocks)
        out[:, 0] = shocks[:, 0] / np.sqrt(1 - rho ** 2)
        for k in range(1, n_t):
            out[:, k] = rho * out[:, k - 1] + shocks[:, k]
        return out

    cost_shock = ar1(0.6, 0.05)     # exogenous within-unit price variation
    demand_shock = ar1(0.5, 0.03)   # unobserved, serially correlated demand

    log_price = (
        2.35 - 0.60 * heat_share[:, None] + supply_cost[:, None]
        + year_price[None, :] + cost_shock - 0.30 * demand_shock
    )
    log_use = (
        9.10 + TRUE_ELASTICITY * log_price + 0.90 * heat_share[:, None]
        + 0.05 * climate[:, None] + year_demand[None, :] + demand_shock
    )
    growth = np.exp(0.009 * t)[None, :] * np.exp(rng.normal(0, 0.004, (n_units, n_t)))
    customers = np.round(customers_base[:, None] * growth)

    price = np.exp(log_price)
    kwh_per_customer = np.exp(log_use)
    sales_mwh = kwh_per_customer * customers / 1000.0
    revenue = price / 100.0 * sales_mwh * 1000.0 / 1e6

    frame = pd.DataFrame(
        {
            "state": np.repeat([f"S{i + 1:02d}" for i in range(n_units)], n_t),
            "year": np.tile(years, n_units),
            "customers": customers.ravel(),
            "sales_mwh": np.round(sales_mwh.ravel(), 3),
            "revenue_million_usd": np.round(revenue.ravel(), 6),
            "price_cents_per_kwh": np.round(price.ravel(), 4),
        }
    )
    return finalize_panel(frame, source="synthetic")


def read_panel_csv(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = set(PANEL_COLUMNS).difference(frame.columns)
    if missing:
        raise ValueError(f"{path} lacks panel columns {sorted(missing)}")
    return frame[PANEL_COLUMNS]
