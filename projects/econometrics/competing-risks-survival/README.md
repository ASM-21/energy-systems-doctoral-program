# Competing-Risks Survival Analysis for DER Interconnection

A transparent standard-library implementation of Kaplan-Meier, Aalen-Johansen cumulative incidence, cause-specific and subdistribution (Fine-Gray) hazards, and multi-state occupation probabilities for interconnection time-to-disposition. The examples are synthetic. This lab exists to teach the methods needed for future application-level interconnection data; it does not estimate any Pennsylvania EDC's processing outcomes.

## Run

```bash
python -m unittest discover -s . -p 'test_*.py' -v
python run_example.py
python ps8_solutions.py            # every number in the Y2-02 Problem Set 8 solutions
python ps8_solutions.py --write-cohort   # regenerate synthetic_cohort.csv from its seed first
```

## Files

- `survival.py`: the original three-cause estimators (approval, withdrawal, denial), one minus Kaplan-Meier net risk, Aalen-Johansen, and an exponential Monte Carlo check.
- `event_history.py`: estimators for any set of causes: Kaplan-Meier with Greenwood standard errors, Nelson-Aalen, Aalen-Johansen, a percentile bootstrap for a CIF, the inverse-probability-of-censoring-weighted subdistribution risk set (whose product-limit estimate reproduces Aalen-Johansen exactly), one-binary-covariate proportional hazards fits (cause-specific Cox or Fine-Gray, Breslow ties), worst-case censoring bounds, the restricted mean, the multi-state Aalen-Johansen estimator, and synthetic generators with analytic benchmarks (a two-stage Markov process and an informative-censoring design).
- `synthetic_cohort.csv`: 400 synthetic applications (seed 2026) with staggered entry over 36 months, a study stage, a facilities stage, and a data cutoff. Large projects withdraw 2.5 times as fast as small ones at each stage; progression rates are equal. Every row is labeled `synthetic`, and the loader rejects any other value.
- `ps8_solutions.py`: prints, as JSON, every number in the [Problem Set 8 worked solutions](../../../courses/year-2/graduate-econometrics-causal-inference/problem-set-08-survival-competing-risks-solutions.md).
- `test_survival.py`, `test_event_history.py`: hand-calculated cases, the subdistribution and Aalen-Johansen identity, Fine-Gray equal to Cox without competing events, recovery of known hazard ratios and occupation probabilities, informative-censoring bias, bounds, and input validation.

## Why competing risks matter

An application may end in approval, withdrawal, or denial. These are distinct terminal events. An application still open at the data cutoff is right-censored. Treating withdrawal and denial as ordinary independent censoring in a Kaplan-Meier analysis estimates a hypothetical net approval risk under an independent-censoring assumption. It does not estimate the observed probability that an application is approved by time t in the presence of competing outcomes.

The Aalen-Johansen estimator updates the event-free probability using all observed causes and allocates probability mass to each cause-specific cumulative-incidence function. With the included six-record test fixture, the approval cumulative incidence is 5/12 at day 3, while one-minus-Kaplan-Meier net approval risk is 7/12. The difference is not a coding defect; it is a different estimand.

## Data structure required for a real application cohort

Each record needs a unique application identifier, a defensible time origin (for example, complete-application date), elapsed follow-up time, terminal event type, censoring date, and covariates known at or before the relevant decision point. Repeated applications from the same project/customer, EDC/feeder clustering, review-level transitions, and changing rule eligibility require explicit treatment.

The example CSV contains synthetic identifiers and durations only. It must never be merged with or described as actual utility application data.

## Monte Carlo estimator validation

The example also simulates 10,000 synthetic applications under constant independent exponential cause-specific hazards, applies administrative censoring, and compares the estimated approval cumulative incidence with its closed-form value. The one-minus-Kaplan-Meier curve is compared with the corresponding net-risk quantity. This tests the estimators against a known data-generating process and demonstrates that the two curves target different probabilities. The simulation is deterministic for a fixed seed and remains a teaching example, not a calibration to Pennsylvania applications.

## Core references

- Aalen, O. O. and Johansen, S. (1978). “An empirical transition matrix for non-homogeneous Markov chains based on censored observations.” *Scandinavian Journal of Statistics*, 5, 141–150. [Journal record](https://www.jstor.org/stable/4615704). Foundational transition-matrix estimator.
- Putter, H., Fiocco, M., and Geskus, R. B. (2007). “Tutorial in biostatistics: competing risks and multi-state models.” *Statistics in Medicine*, 26(11), 2389–2430. [DOI](https://doi.org/10.1002/sim.2712). Practical review of data preparation, cumulative incidence, and multi-state models.
- Fine, J. P. and Gray, R. J. (1999). “A proportional hazards model for the subdistribution of a competing risk.” *Journal of the American Statistical Association*, 94, 496–509. [DOI](https://doi.org/10.1080/01621459.1999.10474144). Regression model for subdistribution hazards. `event_history.py` fits a one-covariate version for teaching; it does not implement the robust variance the model needs, so its Fine-Gray fits report point estimates only.
- Geskus, R. B. (2011). “Cause-specific cumulative incidence estimation and the Fine and Gray model under both left truncation and right censoring.” *Biometrics*, 67(1), 39–49. [DOI](https://doi.org/10.1111/j.1541-0420.2010.01420.x). The weighting argument behind the subdistribution and Aalen-Johansen identity.
- Gray, R. J. (1988). “A class of K-sample tests for comparing the cumulative incidence of a competing risk.” *The Annals of Statistics*, 16(3), 1141–1154. [DOI](https://doi.org/10.1214/aos/1176350951). Group comparison for cumulative-incidence functions.

## Statistical limitations

- Non-informative censoring is required for the relevant estimator; censoring may be informative if difficult applications remain open longer.
- Cause definitions must be mutually exclusive and consistently recorded.
- Time origin and eligibility must be consistent across cohorts.
- The estimators are unadjusted apart from one binary covariate in the hazard models. Multi-covariate regression, robust Fine-Gray variance, Gray's test, frailty, time-varying covariates, delayed entry (left truncation), and cluster-robust inference require an established package; check it against this module on small cases.
- The multi-state estimator assumes a Markov process and independent censoring; `transition_records` gives clock-reset sojourn times for later states.
- The simple implementation assumes events at tied times occur before censoring removals at that time.
- Aalen-Johansen estimates descriptive cumulative incidence; it does not identify a causal effect of a policy change.

See the [Pennsylvania DER interconnection capstone](../../policy-analysis/pa-distribution-interconnection-capstone/README.md) for the public aggregate-data baseline and the application-level data requirements.
