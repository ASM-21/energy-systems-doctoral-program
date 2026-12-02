"""Run the full lab: data audit, descriptives, OLS, diagnostics, prediction.

Source selection (``--source``):

* ``auto`` (default): use the cached EIA extract in ``data/raw/`` if
  ``acquire.py`` has written one, otherwise the synthetic fallback.
* ``public``: require the cached EIA extract. Add ``--acquire`` to download
  it first (needs ``EIA_API_KEY`` and network access).
* ``synthetic``: use the committed synthetic panel. Tests and CI use this.

Every table and figure is regenerated from the panel on each run. Outputs
built from synthetic data carry a SYNTHETIC banner and must never be cited as
evidence about real states.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

import analysis  # noqa: E402
import panel as panel_mod  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW_DIR = HERE / "data" / "raw"
SYNTHETIC_CSV = HERE / "data" / "synthetic_state_panel.csv"
BANNER = "SYNTHETIC TEACHING DATA: NOT EVIDENCE ABOUT ANY REAL STATE"


def load_panel(source: str, raw_dir: Path = RAW_DIR, acquire_first: bool = False) -> pd.DataFrame:
    if source == "auto":
        source = "public" if (raw_dir / "manifest.json").exists() else "synthetic"
    if source == "public":
        if acquire_first:
            import acquire
            acquire.acquire(raw_dir=raw_dir)
        return panel_mod.parse_retail_sales(panel_mod.load_raw_pages(raw_dir))
    if source == "synthetic":
        return panel_mod.read_panel_csv(SYNTHETIC_CSV)
    raise ValueError(f"Unknown source {source!r}")


def _save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=120, metadata={"Software": None})
    plt.close(fig)


def make_figures(data: pd.DataFrame, yearly: pd.DataFrame, fit, loso: pd.DataFrame,
                 main_coef: float, out: Path, synthetic: bool) -> list[str]:
    tag = " [SYNTHETIC]" if synthetic else ""
    names = []
    latest = data[data["year"] == data["year"].max()]

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(latest["log_price"], latest["log_kwh_per_customer"], s=18)
    for _, r in latest.iterrows():
        ax.annotate(r["state"], (r["log_price"], r["log_kwh_per_customer"]), fontsize=6, alpha=0.7)
    slope, intercept = np.polyfit(latest["log_price"], latest["log_kwh_per_customer"], 1)
    xs = np.linspace(latest["log_price"].min(), latest["log_price"].max(), 50)
    ax.plot(xs, intercept + slope * xs, lw=1)
    ax.set_xlabel("log average residential price (cents/kWh)")
    ax.set_ylabel("log residential kWh per customer")
    ax.set_title(f"Cross-section, {int(latest['year'].iloc[0])}: slope {slope:.2f}{tag}")
    _save(fig, out / "fig1_cross_section_latest_year.png"); names.append("fig1_cross_section_latest_year.png")

    fig, ax1 = plt.subplots(figsize=(7, 4))
    ax1.plot(yearly["year"], yearly["kwh_per_customer_weighted"], marker="o", ms=3)
    ax1.set_ylabel("kWh per customer (customer-weighted)")
    ax2 = ax1.twinx()
    ax2.plot(yearly["year"], yearly["price_cents_weighted"], color="tab:orange", marker="s", ms=3)
    ax2.set_ylabel("average price, nominal cents/kWh")
    ax1.set_title(f"National residential use and nominal price{tag}")
    _save(fig, out / "fig2_national_trends.png"); names.append("fig2_national_trends.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(fit.fittedvalues, fit.resid, s=6, alpha=0.5)
    ax.axhline(0, lw=1, color="k")
    ax.set_xlabel("fitted log kWh per customer (M2)")
    ax.set_ylabel("residual")
    ax.set_title(f"Residuals vs fitted, year-FE model{tag}")
    _save(fig, out / "fig3_residuals_vs_fitted.png"); names.append("fig3_residuals_vs_fitted.png")

    fig, ax = plt.subplots(figsize=(5, 5))
    stats.probplot(fit.resid, dist="norm", plot=ax)
    ax.set_title(f"Normal Q-Q of M2 residuals{tag}")
    _save(fig, out / "fig4_residual_qq.png"); names.append("fig4_residual_qq.png")

    d = analysis.two_way_demean(data)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(d["log_price"], d["log_kwh_per_customer"], s=6, alpha=0.5)
    ax.set_xlabel("log price, net of state and year means")
    ax.set_ylabel("log use, net of state and year means")
    ax.set_title(f"Within-state variation behind M3{tag}")
    _save(fig, out / "fig5_within_state_variation.png"); names.append("fig5_within_state_variation.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(loso["coef_log_price"], bins=20)
    ax.axvline(main_coef, color="k", lw=1)
    ax.set_xlabel("M2 coefficient on log price, one state dropped")
    ax.set_ylabel("count")
    ax.set_title(f"Leave-one-state-out sensitivity{tag}")
    _save(fig, out / "fig6_leave_one_state_out.png"); names.append("fig6_leave_one_state_out.png")
    return names


def _round_frame(frame: pd.DataFrame, digits: int = 6) -> pd.DataFrame:
    return frame.round(digits)


def write_report(path: Path, audit: dict, models: pd.DataFrame, diag: dict, sens: pd.DataFrame,
                 loso: pd.DataFrame, cv: dict, truth: dict | None) -> None:
    m = models.set_index("model")
    lines = []
    if truth is not None:
        lines += [f"> **{BANNER}.** Numbers below describe a simulated world with a known answer.", ""]
    lines += [
        "# Lab results",
        "",
        f"Source: {', '.join(audit['source'])}; {audit['n_rows']} state-years, {audit['n_units']} units, "
        f"{audit['first_year']}-{audit['last_year']}; balanced: {audit['balanced']}; "
        f"rows failing the revenue identity: {audit['rows_failing_revenue_identity']}; "
        f"state-years dropped for missing values: {audit['rows_dropped_incomplete']} "
        f"(analysis sample {audit['n_rows_analysis_sample']}).",
        "",
        "## Association (OLS coefficient on log price)",
        "",
        "| Model | Coefficient | SE conventional | SE HC3 | SE clustered by state | 95% CI (clustered) | R squared |",
        "|---|---:|---:|---:|---:|---|---:|",
    ]
    for name, r in m.iterrows():
        lines.append(f"| {name} | {r.coef_log_price:.3f} | {r.se_conventional:.3f} | {r.se_hc3:.3f} | "
                     f"{r.se_cluster_state:.3f} | [{r.ci95_cluster_low:.3f}, {r.ci95_cluster_high:.3f}] | {r.r_squared:.3f} |")
    lines += [
        "",
        "## Diagnostics for M2 (year fixed effects)",
        "",
        f"- Breusch-Pagan LM {diag['breusch_pagan_lm']:.1f} (p = {diag['breusch_pagan_p']:.3g}).",
        f"- RESET (squares and cubes of fitted values) F = {diag['reset_f']:.2f} (p = {diag['reset_p']:.3g}).",
        f"- Jarque-Bera {diag['jarque_bera']:.1f} (p = {diag['jarque_bera_p']:.3g}).",
        f"- Within-state residual AR(1) correlation {diag['residual_within_state_ar1']:.2f}.",
        f"- {diag['n_above_cooks_threshold']} observations exceed Cook's distance 4/n; largest {diag['max_cooks_distance']:.3f} "
        f"({diag['most_influential'][0]['state']} {diag['most_influential'][0]['year']}).",
        f"- Leave-one-state-out coefficient range [{loso['coef_log_price'].min():.3f}, {loso['coef_log_price'].max():.3f}].",
        "",
        "## Sensitivity",
        "",
        "| Case | Coefficient | SE clustered | n |",
        "|---|---:|---:|---:|",
    ]
    for _, r in sens.iterrows():
        lines.append(f"| {r['case']} | {r.coef_log_price:.3f} | {r.se_cluster_state:.3f} | {int(r.n_obs)} |")
    lines += [
        "",
        "## Prediction (5-fold cross-validation, folds by state)",
        "",
        f"- Year-mean baseline RMSE {cv['rmse_year_mean_baseline']:.3f} log points (out-of-sample R squared {cv['oos_r2_baseline']:.3f}).",
        f"- Year FE plus log price RMSE {cv['rmse_year_fe_plus_log_price']:.3f} (out-of-sample R squared {cv['oos_r2_model']:.3f}).",
        "",
        "Better prediction does not mean the coefficient is a demand elasticity.",
    ]
    if truth is not None:
        lines += [
            "",
            "## Causal check (synthetic only: the true elasticity is known)",
            "",
            f"- True causal elasticity in the data-generating process: {truth['true_elasticity']:.3f}.",
            f"- M2 (year FE) estimate {truth['M2_year_fe']:.3f}: bias {truth['M2_year_fe'] - truth['true_elasticity']:+.3f}, "
            "mostly from the time-invariant heating-share confounder, plus the simultaneity that M3 keeps.",
            f"- M3 (two-way FE) estimate {truth['M3_two_way_fe']:.3f}: bias {truth['M3_two_way_fe'] - truth['true_elasticity']:+.3f}, "
            "from prices responding to demand shocks, which fixed effects cannot remove.",
        ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(source: str = "auto", output_dir: Path | None = None, acquire_first: bool = False,
        raw_dir: Path = RAW_DIR) -> dict:
    data = load_panel(source, raw_dir=raw_dir, acquire_first=acquire_first)
    synthetic = (data["source"] == "synthetic").all()
    label = "synthetic" if synthetic else "public"
    out = Path(output_dir) if output_dir else HERE / "outputs" / label
    out.mkdir(parents=True, exist_ok=True)

    audit = panel_mod.audit_panel(data)
    if audit["duplicate_keys"] or audit["rows_failing_revenue_identity"]:
        print("WARNING: data audit found problems; read the audit in results.json before interpreting models")
    full_panel = data
    data, n_dropped = analysis.analysis_sample(full_panel)
    audit["rows_dropped_incomplete"] = n_dropped
    audit["n_rows_analysis_sample"] = int(len(data))
    if n_dropped:
        print(f"WARNING: {n_dropped} state-years lack a modelling variable and are excluded from every model")
    desc = analysis.describe(data)
    yearly = analysis.yearly_summary(data)
    models, fits = analysis.fit_models(data)
    main_fit = fits[analysis.MAIN_SPEC]
    diag = analysis.diagnostics(data, main_fit)
    loso = analysis.leave_one_state_out(data)
    sens = analysis.sensitivity(data)
    cv = analysis.grouped_cv(data)
    truth = None
    if synthetic:
        coef = models.set_index("model")["coef_log_price"]
        truth = {"true_elasticity": panel_mod.TRUE_ELASTICITY,
                 "M1_pooled": float(coef["M1_pooled"]),
                 "M2_year_fe": float(coef["M2_year_fe"]),
                 "M3_two_way_fe": float(coef["M3_two_way_fe"])}

    full_panel.to_csv(out / "panel.csv", index=False)
    _round_frame(desc).to_csv(out / "table_descriptive.csv")
    _round_frame(yearly).to_csv(out / "table_yearly.csv", index=False)
    _round_frame(models).to_csv(out / "table_models.csv", index=False)
    _round_frame(sens).to_csv(out / "table_sensitivity.csv", index=False)
    _round_frame(loso).to_csv(out / "table_leave_one_state_out.csv", index=False)
    figures = make_figures(data, yearly, main_fit, loso, float(main_fit.params["log_price"]), out, synthetic)
    write_report(out / "report.md", audit, models, diag, sens, loso, cv, truth)

    results = {
        "banner": BANNER if synthetic else None,
        "audit": audit,
        "models": json.loads(_round_frame(models).to_json(orient="records")),
        "diagnostics_M2": diag,
        "prediction_grouped_cv": cv,
        "synthetic_truth_check": truth,
        "figures": figures,
    }
    (out / "results.json").write_text(json.dumps(results, indent=2, default=float) + "\n", encoding="utf-8")
    print((out / "report.md").read_text(encoding="utf-8"))
    print(f"Wrote outputs to {out}")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", choices=["auto", "public", "synthetic"], default="auto")
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--acquire", action="store_true", help="download the EIA extract first (needs EIA_API_KEY)")
    parser.add_argument("--write-synthetic", action="store_true",
                        help="regenerate data/synthetic_state_panel.csv from the seeded generator and exit")
    args = parser.parse_args()
    if args.write_synthetic:
        panel_mod.generate_synthetic_panel().to_csv(SYNTHETIC_CSV, index=False)
        print(f"Wrote {SYNTHETIC_CSV}")
        return
    run(args.source, args.output_dir, args.acquire)


if __name__ == "__main__":
    main()
