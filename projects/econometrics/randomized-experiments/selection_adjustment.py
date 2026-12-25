"""Selection on observables with one discrete covariate (Y2-02 module 2).

Standard library only, exact rational arithmetic. Input is a list of cells,
one per covariate value x, each with the number of units ``n``, the number
treated ``treated``, and the observed mean outcomes among treated
(``mean_treated``) and untreated (``mean_control``) units in that cell.

Under conditional independence, (Y(1), Y(0)) independent of D given X, and
overlap, 0 < P(D=1 | X) < 1, the within-cell contrasts identify the
conditional effects. The functions return:

* the naive difference in means;
* ATE, ATT and ATU by the g-formula (standardization);
* the same ATE and ATT by inverse-probability weighting;
* OLS coefficients from regressions of Y on D (short), on D and X (long)
  and on D, X and D * (X - mean X) (interacted), computed exactly from cell
  means, and the omitted-variable-bias identity linking short and long.

The example cells are synthetic teaching numbers, not estimates for any
utility.
"""
from __future__ import annotations

from fractions import Fraction
import json

EXAMPLE_CELLS = (
    # x = 1 marks a large project. Synthetic numbers for Problem Set 1,
    # Problem 8.
    {"x": 0, "n": 600, "treated": 400, "mean_treated": "0.80", "mean_control": "0.70"},
    {"x": 1, "n": 400, "treated": 100, "mean_treated": "0.50", "mean_control": "0.35"},
)


def _cells(cells):
    out = []
    seen = set()
    if not cells:
        raise ValueError("at least one cell is required")
    for cell in cells:
        n, d = cell["n"], cell["treated"]
        if not isinstance(n, int) or not isinstance(d, int) or n <= 0:
            raise ValueError("n and treated must be integers with n > 0")
        if not 0 < d < n:
            raise ValueError(f"overlap fails in cell x={cell['x']}: treated must be in (0, n)")
        if cell["x"] in seen:
            raise ValueError("covariate values must be distinct")
        seen.add(cell["x"])
        out.append({"x": Fraction(cell["x"]), "n": Fraction(n), "d": Fraction(d),
                    "y1": Fraction(str(cell["mean_treated"])),
                    "y0": Fraction(str(cell["mean_control"]))})
    return out


def naive_difference(cells):
    c = _cells(cells)
    treated = sum(k["d"] for k in c)
    control = sum(k["n"] - k["d"] for k in c)
    return (sum(k["d"] * k["y1"] for k in c) / treated
            - sum((k["n"] - k["d"]) * k["y0"] for k in c) / control)


def standardized_effects(cells):
    """ATE, ATT and ATU by the g-formula."""
    c = _cells(cells)
    n = sum(k["n"] for k in c)
    treated = sum(k["d"] for k in c)
    control = n - treated
    tau = [k["y1"] - k["y0"] for k in c]
    return {
        "ate": sum(k["n"] * t for k, t in zip(c, tau)) / n,
        "att": sum(k["d"] * t for k, t in zip(c, tau)) / treated,
        "atu": sum((k["n"] - k["d"]) * t for k, t in zip(c, tau)) / control,
        "propensity": {int(k["x"]): k["d"] / k["n"] for k in c},
    }


def ipw_effects(cells):
    """Horvitz-Thompson ATE and ATT computed unit by unit from the cells.

    Treated units get weight 1/e(x) and controls 1/(1 - e(x)) for the ATE;
    for the ATT treated units get weight 1 and controls e(x)/(1 - e(x)).
    In a saturated cell model these reproduce the g-formula exactly.
    """
    c = _cells(cells)
    n = sum(k["n"] for k in c)
    treated = sum(k["d"] for k in c)
    ate = Fraction(0)
    att_control = Fraction(0)
    for k in c:
        e = k["d"] / k["n"]
        ate += k["d"] * k["y1"] / e - (k["n"] - k["d"]) * k["y0"] / (1 - e)
        att_control += (k["n"] - k["d"]) * k["y0"] * e / (1 - e)
    att = sum(k["d"] * k["y1"] for k in c) / treated - att_control / treated
    return {"ate": ate / n, "att": att}


def _solve(matrix, vector):
    """Exact Gaussian elimination for a small square system."""
    size = len(vector)
    a = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(size):
        pivot = next((r for r in range(col, size) if a[r][col] != 0), None)
        if pivot is None:
            raise ValueError("regressors are collinear")
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(size):
            if r != col and a[r][col] != 0:
                factor = a[r][col] / a[col][col]
                a[r] = [u - factor * v for u, v in zip(a[r], a[col])]
    return [a[i][size] / a[i][i] for i in range(size)]


def _ols(groups, columns):
    """OLS on unit-level data whose regressors are constant within groups.

    ``groups`` is a list of (count, regressor dict, mean outcome). Because
    regressors do not vary within a group, the unit-level OLS coefficients
    equal weighted least squares on the group means.
    """
    names = ["const"] + columns
    xtx = [[Fraction(0)] * len(names) for _ in names]
    xty = [Fraction(0)] * len(names)
    for count, regs, mean in groups:
        row = [Fraction(1)] + [regs[c] for c in columns]
        for i, u in enumerate(row):
            xty[i] += count * u * mean
            for j, v in enumerate(row):
                xtx[i][j] += count * u * v
    return dict(zip(names, _solve(xtx, xty)))


def regression_and_ovb(cells):
    """Short (Y on D) and long (Y on D, X) OLS and the OVB identity.

    beta_short = beta_long + gamma * delta, where gamma is the long
    regression's coefficient on X and delta is the coefficient from the
    auxiliary regression of X on D.
    """
    c = _cells(cells)
    groups = []
    for k in c:
        groups.append((k["d"], {"d": Fraction(1), "x": k["x"]}, k["y1"]))
        groups.append((k["n"] - k["d"], {"d": Fraction(0), "x": k["x"]}, k["y0"]))
    short = _ols(groups, ["d"])
    long = _ols(groups, ["d", "x"])
    aux = _ols([(cnt, regs, regs["x"]) for cnt, regs, _ in groups], ["d"])
    weights = [k["n"] * (k["d"] / k["n"]) * (1 - k["d"] / k["n"]) for k in c]
    variance_weighted = (sum(w * (k["y1"] - k["y0"]) for w, k in zip(weights, c))
                         / sum(weights))
    xbar = sum(k["n"] * k["x"] for k in c) / sum(k["n"] for k in c)
    inter = _ols([(cnt, {**regs, "dx": regs["d"] * (regs["x"] - xbar)}, y)
                  for cnt, regs, y in groups], ["d", "x", "dx"])
    return {
        "beta_short": short["d"], "beta_long": long["d"], "gamma_x": long["x"],
        "beta_interacted_centered": inter["d"],
        "delta_x_on_d": aux["d"], "ovb": long["x"] * aux["d"],
        "identity_holds": short["d"] == long["d"] + long["x"] * aux["d"],
        "conditional_variance_weighted_effect": variance_weighted,
        "variance_weights": {int(k["x"]): w for k, w in zip(c, weights)},
    }


def _show(value):
    if isinstance(value, Fraction):
        return {"exact": str(value), "decimal": round(float(value), 6)}
    if isinstance(value, dict):
        return {str(k): _show(v) for k, v in value.items()}
    return value


def main():
    result = {
        "synthetic_data_only": True,
        "naive_difference": naive_difference(EXAMPLE_CELLS),
        "standardized": standardized_effects(EXAMPLE_CELLS),
        "ipw": ipw_effects(EXAMPLE_CELLS),
        "regression": regression_and_ovb(EXAMPLE_CELLS),
    }
    print(json.dumps(_show(result), indent=1))


if __name__ == "__main__":
    main()
