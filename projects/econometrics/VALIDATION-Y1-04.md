# Y1-04 Reproducible Econometrics Lab: Validation Record

**Scope:** the end-to-end empirical lab of [Y1-04 Quantitative Methods](../../courses/year-1/y1-04-quantitative-methods/README.md): the [EIA state residential electricity panel](eia-state-residential-panel/README.md) (public data with a synthetic fallback), supported by the [OLS and robust inference lab](ols-energy-demand/README.md).  
**Status:** the lab materials meet the acceptance criteria below. This records what the code, tests and documentation demonstrate. It is not evidence that a learner has completed the course, and it reports no findings about real states.  
**Last checked:** 2026-12-24.

## Acceptance criteria and evidence

| Criterion | Evidence in the repository | Verdict |
|---|---|---|
| Research question, estimand, unit of observation and data dictionary | The EIA lab README states the research question (state-year co-movement of use per customer and average price net of year shocks), the population, the unit (a state-year, residential sector, 50 states plus DC), the primary estimand `b2` written out by Frisch-Waugh-Lovell, and two comparison models. The data dictionary is a README table and, new in this change, the machine-readable [`data-dictionary.csv`](eia-state-residential-panel/data-dictionary.csv), held to the panel schema, the README table and the committed synthetic CSV by `test_data_dictionary.py` (5 tests). The OLS lab has its own [data dictionary](ols-energy-demand/data-dictionary.md). | Met |
| Scripted acquisition and cleaning, or a documented static public extract | `acquire.py` requests EIA Open Data API v2 `electricity/retail-sales` (residential, annual, 2001 to 2023), caches every page verbatim with SHA-256 hashes and a manifest (API key redacted), and reuses the cache only when hashes verify. `panel.py` filters sectors and aggregate rows, converts units, keeps missing values missing and refuses unit changes, duplicate keys and non-positive values. Tests cover all of this against a hand-made fixture and a fake HTTP opener, so CI never touches the network. | Met |
| Descriptive analysis and OLS with diagnostics | Descriptive and by-year tables, six figures, pooled, year fixed-effects and two-way fixed-effects OLS with conventional, HC3 and state-clustered (CR1) standard errors; Breusch-Pagan, RESET, Jarque-Bera, within-state residual AR(1), Cook's distance and condition number on the main model; weighted, split-period and leave-one-state-out sensitivity. | Met |
| Clear distinction between association, prediction and causal inference | A dedicated README section separates the three. Prediction is grouped five-fold cross-validation by state. On the synthetic panel, whose true elasticity (-0.150) is known, the main estimate is -0.401 with a clustered interval that excludes the truth, which the README presents as "precise and wrong". The two-way model removes the fixed confounder but not price feedback. | Met |
| Unit tests, pinned environment, reproducible figures and tables, limitations | Unit tests in `test_panel.py`, `test_analysis.py` and `test_data_dictionary.py`, run in CI on Python 3.12 (`.github/workflows/test-python.yml`). `requirements.txt` pins exact versions of NumPy, pandas, SciPy, statsmodels and Matplotlib. Two reruns must produce byte-identical tables, report and panel and, new in this change, byte-identical figures. The README has a limitations section (average nominal price, aggregation, coverage, omitted variables, few clusters, synthetic answers not transferring). | Met |

## What CI runs and what the owner runs

- **CI and tests** use the deterministic synthetic panel (`data/synthetic_state_panel.csv`, regenerated and checked for an exact match) and API-shaped synthetic records on the public code path. Every synthetic output carries the banner "SYNTHETIC TEACHING DATA: NOT EVIDENCE ABOUT ANY REAL STATE".
- **The real-data run** needs a free EIA API key and network access, so it is done by the repository owner on a local machine (`python acquire.py`, then `python run.py --source public`). No EIA response is committed: `data/raw/` is git-ignored, and the extract is reproducible from the script and its manifest. The parser was corrected on 2026-12-23 to accept the live API's unit spellings after a live request exposed the mismatch. No real-data results are reported in the repository, and none should be until the audit in `results.json` has been read.

## Honest limits

- The OLS lab (`ols-energy-demand`) pins version ranges rather than exact versions; only the EIA panel lab, the lab these criteria target, has an exact-pin environment.
- Byte-identical figures hold within the pinned environment. A different Matplotlib or FreeType build can change pixels without changing any number.
- The causal question (the price elasticity of residential demand) is deliberately left unanswered; a defensible design belongs to the [Year 2 econometrics course](../../courses/year-2/graduate-econometrics-causal-inference/README.md).

## How to reproduce

```bash
cd projects/econometrics/eia-state-residential-panel
python -m pip install -r requirements.txt
python -m unittest discover -s . -p "test_*.py" -v
python run.py --source synthetic --output-dir outputs/synthetic
```
