"""Descriptive analysis, OLS, diagnostics, prediction and sensitivity.

Three kinds of claim are kept separate on purpose:

* association: OLS coefficients describe the best linear predictor of log use
  given log price and fixed effects in this population of state-years;
* prediction: grouped cross-validation scores how well price predicts use for
  states the model has not seen, which says nothing about why;
* causation: the price elasticity of demand is a different estimand that this
  design does not identify (see README). On the synthetic panel the true
  elasticity is known, so the gap between the two can be measured.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan, linear_reset

SPECS = {
    "M1_pooled": "log_kwh_per_customer ~ log_price",
    "M2_year_fe": "log_kwh_per_customer ~ log_price + C(year)",
    "M3_two_way_fe": "log_kwh_per_customer ~ log_price + C(year) + C(state)",
}
MAIN_SPEC = "M2_year_fe"
MODEL_COLUMNS = ["state", "year", "customers", "sales_mwh", "revenue_million_usd",
                 "price_cents_per_kwh", "log_kwh_per_customer", "log_price"]


def analysis_sample(panel: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Complete-case sample for every model, table and figure.

    Rows missing any modelling variable are dropped once, here, so that every
    estimator, cluster-group vector, residual and influence index refers to
    the same rows in the same order. Returns the sample and the number of
    rows dropped; the caller reports that count next to the audit.
    """
    keep = panel[MODEL_COLUMNS].notna().all(axis=1)
    return panel.loc[keep].reset_index(drop=True), int((~keep).sum())


def _require_complete(panel: pd.DataFrame) -> None:
    if panel[MODEL_COLUMNS].isna().any().any():
        raise ValueError("panel has missing modelling values; pass it through analysis_sample() first")


def describe(panel: pd.DataFrame) -> pd.DataFrame:
    cols = ["kwh_per_customer", "price_cents_per_kwh", "customers", "log_kwh_per_customer", "log_price"]
    out = panel[cols].describe(percentiles=[0.25, 0.5, 0.75]).T
    out = out.rename(columns={"50%": "median", "25%": "p25", "75%": "p75"})
    out.index.name = "variable"
    return out[["count", "mean", "std", "min", "p25", "median", "p75", "max"]]


def yearly_summary(panel: pd.DataFrame) -> pd.DataFrame:
    """Customer-weighted national figures and the cross-state dispersion by year."""
    def agg(g: pd.DataFrame) -> pd.Series:
        sales_kwh = (g["sales_mwh"] * 1000.0).sum()
        return pd.Series({
            "states": g["state"].nunique(),
            "kwh_per_customer_weighted": sales_kwh / g["customers"].sum(),
            "price_cents_weighted": g["revenue_million_usd"].sum() * 1e8 / sales_kwh,
            "sd_log_kwh_per_customer": g["log_kwh_per_customer"].std(ddof=1),
            "sd_log_price": g["log_price"].std(ddof=1),
            "corr_log_price_log_use": g["log_price"].corr(g["log_kwh_per_customer"]),
        })
    return panel.groupby("year")[list(panel.columns)].apply(agg).reset_index()


def _fit(panel: pd.DataFrame, formula: str, cov: str, weights=None):
    _require_complete(panel)
    model = smf.wls(formula, data=panel, weights=weights) if weights is not None else smf.ols(formula, data=panel)
    if cov == "cluster":
        groups = pd.factorize(panel["state"])[0]
        return model.fit(cov_type="cluster", cov_kwds={"groups": groups})
    if cov == "HC3":
        return model.fit(cov_type="HC3")
    return model.fit()


def fit_models(panel: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rows, fits = [], {}
    for name, formula in SPECS.items():
        conv = _fit(panel, formula, "nonrobust")
        hc3 = _fit(panel, formula, "HC3")
        clus = _fit(panel, formula, "cluster")
        fits[name] = conv
        b = conv.params["log_price"]
        se_c = clus.bse["log_price"]
        crit = stats.t.ppf(0.975, panel["state"].nunique() - 1)
        rows.append({
            "model": name,
            "coef_log_price": b,
            "se_conventional": conv.bse["log_price"],
            "se_hc3": hc3.bse["log_price"],
            "se_cluster_state": se_c,
            "ci95_cluster_low": b - crit * se_c,
            "ci95_cluster_high": b + crit * se_c,
            "r_squared": conv.rsquared,
            "n_obs": int(conv.nobs),
            "n_states": int(panel["state"].nunique()),
        })
    return pd.DataFrame(rows), fits


def residual_ar1(panel: pd.DataFrame, resid: pd.Series) -> float:
    """Pooled first-order autocorrelation of residuals within state."""
    frame = panel[["state", "year"]].assign(e=resid.values).sort_values(["state", "year"])
    frame["e_lag"] = frame.groupby("state")["e"].shift(1)
    frame = frame.dropna()
    return float(np.corrcoef(frame["e"], frame["e_lag"])[0, 1])


def diagnostics(panel: pd.DataFrame, fit) -> dict:
    resid = fit.resid
    exog = fit.model.exog
    bp_lm, bp_p, _, _ = het_breuschpagan(resid, exog)
    reset = linear_reset(fit, power=3, use_f=True)
    jb_stat, jb_p = stats.jarque_bera(resid)
    influence = fit.get_influence()
    cooks = influence.cooks_distance[0]
    top = np.argsort(cooks)[::-1][:5]
    exog_cols = [i for i, n in enumerate(fit.model.exog_names) if n != "Intercept"]
    return {
        "breusch_pagan_lm": float(bp_lm),
        "breusch_pagan_p": float(bp_p),
        "reset_f": float(reset.fvalue),
        "reset_p": float(reset.pvalue),
        "jarque_bera": float(jb_stat),
        "jarque_bera_p": float(jb_p),
        "residual_within_state_ar1": residual_ar1(panel, resid),
        "max_cooks_distance": float(cooks.max()),
        "cooks_threshold_4_over_n": 4.0 / len(panel),
        "n_above_cooks_threshold": int((cooks > 4.0 / len(panel)).sum()),
        "most_influential": [
            {"state": panel.iloc[i]["state"], "year": int(panel.iloc[i]["year"]), "cooks_d": float(cooks[i])}
            for i in top
        ],
        "condition_number": float(np.linalg.cond(exog[:, exog_cols] if exog_cols else exog)),
    }


def leave_one_state_out(panel: pd.DataFrame, formula: str = SPECS[MAIN_SPEC]) -> pd.DataFrame:
    rows = []
    for state in sorted(panel["state"].unique()):
        sub = panel[panel["state"] != state]
        rows.append({"dropped_state": state, "coef_log_price": smf.ols(formula, data=sub).fit().params["log_price"]})
    return pd.DataFrame(rows)


def sensitivity(panel: pd.DataFrame) -> pd.DataFrame:
    """Specification checks around the main associational estimate."""
    f = SPECS[MAIN_SPEC]
    mid = int(np.median(sorted(panel["year"].unique())))
    cases = {
        "main (unweighted, all years)": (panel, None),
        "customer-weighted (WLS)": (panel, panel["customers"]),
        f"years <= {mid}": (panel[panel["year"] <= mid], None),
        f"years > {mid}": (panel[panel["year"] > mid], None),
    }
    rows = []
    for label, (data, w) in cases.items():
        fit = _fit(data, f, "cluster", weights=w)
        rows.append({"case": label, "coef_log_price": fit.params["log_price"],
                     "se_cluster_state": fit.bse["log_price"], "n_obs": int(fit.nobs)})
    return pd.DataFrame(rows)


def grouped_cv(panel: pd.DataFrame, k: int = 5, seed: int = 7) -> dict:
    """Predict log use for held-out states; folds never split a state."""
    states = np.array(sorted(panel["state"].unique()))
    rng = np.random.default_rng(seed)
    folds = np.array_split(rng.permutation(states), k)
    y = panel["log_kwh_per_customer"].to_numpy()
    pred_base = np.full(len(panel), np.nan)
    pred_model = np.full(len(panel), np.nan)
    for held in folds:
        test = panel["state"].isin(held).to_numpy()
        train = panel.loc[~test]
        year_mean = train.groupby("year")["log_kwh_per_customer"].mean()
        pred_base[test] = panel.loc[test, "year"].map(year_mean).to_numpy()
        fit = smf.ols(SPECS[MAIN_SPEC], data=train).fit()
        pred_model[test] = fit.predict(panel.loc[test]).to_numpy()
    def rmse(p):
        return float(np.sqrt(np.mean((y - p) ** 2)))
    sst = float(np.sum((y - y.mean()) ** 2))
    return {
        "folds": k,
        "fold_states": [sorted(f.tolist()) for f in folds],
        "rmse_year_mean_baseline": rmse(pred_base),
        "rmse_year_fe_plus_log_price": rmse(pred_model),
        "oos_r2_baseline": 1 - float(np.sum((y - pred_base) ** 2)) / sst,
        "oos_r2_model": 1 - float(np.sum((y - pred_model) ** 2)) / sst,
    }


def two_way_demean(panel: pd.DataFrame, cols=("log_price", "log_kwh_per_customer"),
                   tol: float = 1e-12, max_iter: int = 1000) -> pd.DataFrame:
    """Remove state and year means by alternating projections.

    One pass of "minus state mean, minus year mean, plus grand mean" is exact
    only for a balanced panel; iterating to convergence is exact for an
    unbalanced one too, so the M3 slope equals the slope of these residuals.
    """
    d = panel[["state", "year", *cols]].copy()
    for col in cols:
        x = d[col] - d[col].mean()
        for _ in range(max_iter):
            x_new = x - x.groupby(d["state"]).transform("mean")
            x_new = x_new - x_new.groupby(d["year"]).transform("mean")
            if float(np.max(np.abs(x_new - x))) < tol:
                x = x_new
                break
            x = x_new
        d[col] = x
    return d


def closed_form_coef(panel: pd.DataFrame) -> float:
    """Frisch-Waugh-Lovell check of the M2 slope: demean both sides by year."""
    d = panel[["year", "log_price", "log_kwh_per_customer"]].copy()
    for col in ("log_price", "log_kwh_per_customer"):
        d[col] = d[col] - d.groupby("year")[col].transform("mean")
    x, yv = d["log_price"].to_numpy(), d["log_kwh_per_customer"].to_numpy()
    return float(x @ yv / (x @ x))

