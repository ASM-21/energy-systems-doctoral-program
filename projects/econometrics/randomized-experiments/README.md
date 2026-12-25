# Randomized Experiments, Power, and Randomization Inference

A standard-library teaching implementation for complete random assignment, difference-in-means estimation, Neyman standard errors, Monte Carlo Fisher randomization tests, normal-approximation minimum detectable effects, and cluster design effects.

## Run

```bash
python -m unittest -v
python run_example.py
```

## Methods

- **Complete randomization:** assigns a fixed number of units to treatment while preserving the treatment count.
- **Difference in means:** estimates the ITT under randomized assignment.
- **Neyman standard error:** uses separate sample variances for treatment and control groups.
- **Randomization inference:** permutes assignment labels while preserving the complete-randomization design and tests the sharp null of no effect for any unit.
- **MDE:** uses a normal approximation for a two-sided 5% test and 80% power.
- **Cluster design effect:** uses (1+(m-1)\rho) as a first-order approximation; it does not replace cluster-level power analysis.

## Selection on observables (module 2 companion)

`selection_adjustment.py` works the Y2-02 Problem Set 1, Problem 8 example with exact rational arithmetic: naive difference, propensity scores and overlap, ATE, ATT and ATU by the g-formula and by inverse-probability weighting, and the short, long and interacted OLS regressions with the omitted-variable-bias identity \(\beta_s=\beta_l+\gamma\delta\). It shows that OLS with an additive covariate weights cell effects by \(n_x e(x)(1-e(x))\), giving 0.118 when the ATE is 0.12 and the ATT is 0.11. Run `python selection_adjustment.py`. The cells are synthetic and the identification still rests on conditional independence, which no regression output can establish.

## Deterministic example check

With the fixed example seeds, the synthetic run produces an ITT near 0.1174, Neyman standard error near 0.0379, Monte Carlo randomization p-value near 0.0015, approximate MDE near 0.0863, and cluster design effect 1.95. These values are a reproducibility check for one synthetic realization, not an empirical estimate or a calibrated power analysis.

## Scope and limitations

The code uses synthetic continuous outcomes and is not an empirical evaluation. The randomization test assumes the assignment mechanism implemented in the code; stratified or cluster randomization requires corresponding constrained permutations. The MDE approximation assumes a known/estimated standard deviation and ignores small-sample degrees-of-freedom adjustments. Cluster design effect is only a rough approximation and can be misleading with few clusters, unequal cluster sizes, or heterogeneous ICCs.

The example demonstrates methods, not evidence that application assistance would change utility processing outcomes. Ethical review, operational feasibility, treatment definition, interference, and external validity must be addressed in a real pilot.

See [Graduate Econometrics Problem Set 1](../../../courses/year-2/graduate-econometrics-causal-inference/problem-set-01-potential-outcomes.md) (Problem 8) and [Problem Set 2](../../../courses/year-2/graduate-econometrics-causal-inference/problem-set-02-randomized-experiments.md) and its [worked solutions](../../../courses/year-2/graduate-econometrics-causal-inference/problem-set-02-randomized-experiments-solutions.md).
