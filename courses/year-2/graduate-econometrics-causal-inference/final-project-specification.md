# Y2-02 Final Project: Policy-Evaluation Paper or Research-Design Paper

**Module:** 11 (research synthesis)  
**Suggested effort:** 14–18 hours over 4–6 weeks, inside the course's 60–75 hour budget  
**Prerequisites:** Problem Sets 1–8, including the research memos in Problem 7 of Problem Set 1, Problem 8 of Problem Set 7 and Problem 8 of Problem Set 8  
**Assessment:** self-assessed against the rubric below and, where possible, reviewed by a reader outside the program. No answer key exists.

The final project is where an estimand, an assignment mechanism and a dataset meet. The learner picks one energy-policy or infrastructure question, freezes a pre-analysis plan before looking at outcomes, and then either estimates the effect with a defensible design or shows, with evidence, why the available data cannot identify it. Both are acceptable outcomes. A well-argued decision not to estimate a causal effect can earn full marks; a causal claim without a credible design cannot pass.

## Choosing a question

Pick one question in one of these areas. Each names the problem sets and labs that can serve as a starting point.

| Area | Example question | Starting points |
|---|---|---|
| Interconnection time-to-disposition | How did the cumulative incidence of agreement within 18 months change after a queue rule change, relative to a size class the rule did not affect? | PS3, PS8; [competing-risks lab](../../../projects/econometrics/competing-risks-survival/README.md); [DID lab](../../../projects/econometrics/difference-in-differences/README.md) |
| State or utility policy change | Did a state's net-metering or rate-design change alter residential prices or adoption, compared with a synthetic comparison built from other states? | PS5, PS6; [synthetic-control lab](../../../projects/econometrics/synthetic-control/README.md); [EIA state panel](../../../projects/econometrics/eia-state-residential-panel/README.md) |
| Staggered adoption | What is the cohort-time effect of a program adopted by states in different years, and how far does a two-way fixed-effects estimate depart from it? | PS3; [DID lab](../../../projects/econometrics/difference-in-differences/README.md) |
| Thresholds and eligibility | Does a capacity threshold for simplified review create bunching or a discontinuity in time to decision? | PS4; regression-discontinuity notes in its solutions |
| Pilot design | What sample size, assignment unit and outcome would a randomized application-assistance pilot need to detect a policy-relevant effect? | PS2, PS7; [randomized-experiments lab](../../../projects/econometrics/randomized-experiments/README.md) |
| Time-series intervention | Did a market rule change shift a public price or load series, once seasonality, trends and concurrent shocks are modeled? | PS6; [interrupted-time-series lab](../../../projects/econometrics/interrupted-time-series/README.md) |

A good question names the estimand and its population, the treatment and the comparison, the outcome and its horizon, and states in advance what result would change the conclusion. It is narrow enough to finish in about 15 hours. Questions about the Pennsylvania capstone must respect its documented limits: its 2023–2025 aggregate panel predates the 2026 changes and has no application-level outcomes (see [Problem Set 1, Problem 7](problem-set-01-potential-outcomes-solutions.md#problem-7-research-memo-defensible-answer)), so it supports a design paper, not an effect estimate.

## Two tracks

- **Track A, empirical paper.** Public data (or a clearly labeled synthetic stand-in where public data are being acquired) that can support the estimand, an estimator chosen after the identification argument, diagnostics, sensitivity analyses and a policy interpretation. 3,000–5,000 words.
- **Track B, research-design paper.** Used when no available dataset can identify the estimand. It contains the full pre-analysis plan, a demonstration on synthetic data generated from a stated model with known answers (so that the estimator is shown to recover the truth when the design holds and to fail when a named assumption fails), a precise list of the data that would be needed, and the power or precision such data would give. 3,000–4,000 words.

The track is chosen in week 1 and recorded in the plan. Switching from A to B after outcome data have been examined is allowed and must be logged as a deviation (template section 14), with the reason.

## Required components

Each component maps to sections of the [pre-analysis plan template](pre-analysis-plan-template.md).

1. **Pre-analysis plan, frozen before outcomes are examined (template sections 1–12 and 16).** Version and date, estimand in notation, treatment and comparison, assignment mechanism, identification assumptions with the evidence that could contradict each, estimator, inference and clustering level, censoring and competing events where relevant, power or minimum detectable effect, and a decision rule. Commit it to the repository before the analysis code reads any outcome variable; the commit date is the freeze date.
2. **Institutional and literature review (2–3 pages; template section 2).** The governing rule, tariff or order identified by title, version and effective date, and at least six sources, including at least three peer-reviewed methods or applied papers, each verified against the publisher.
3. **Data provenance and measurement audit (template sections 7 and 15).** Source URLs, retrieval dates, file hashes, a data dictionary, exclusions with counts, and a reconciliation of at least one total against an official published figure. No confidential utility, customer or employer data. Synthetic data are labeled as synthetic in file names, columns and text.
4. **Identification argument (2–3 pages; template section 8).** A causal graph or exposure mapping, the assumptions in words and equations, the strongest threat to the design and why it does or does not overturn the conclusion, and the variables that must not be controlled for (mediators, colliders, post-treatment selection).
5. **Estimation and diagnostics (template sections 9 and 12).** The primary estimator as pre-registered, the diagnostics the design calls for (pre-trends and event-study coefficients, pre-period fit and placebos, first-stage strength, density and covariate continuity at a cutoff, censoring diagnostics and bounds), and at least two pre-registered sensitivity analyses tied to named threats.
6. **Spillovers, clustering, dependence and external validity (template sections 3, 8 and 9).** Which of these matter for the question and how the design handles each; an explicit statement of the population to which the estimate applies.
7. **Deviations log (template section 14).** Every change from the frozen plan, dated, with whether outcomes had been seen. Analyses added after seeing results are labeled exploratory.
8. **Reproducibility package (template section 15).** A README with run instructions, pinned dependencies, tests for any new estimator (including at least one check against a case with a known answer), CI passing, and every table and figure regenerated from code from a clean clone.
9. **Defense and self-assessment.** A written defense (1,000–1,500 words) or recorded oral defense answering three questions: what would have to be true for the estimate to be wrong, which result would have changed the conclusion, and what the paper does not show. Close with a self-assessment against the rubric.

## Milestones

| Week | Milestone | Evidence |
|---|---|---|
| 1 | Question, track and estimand chosen; data feasibility checked without examining outcomes | Scope page in the research log |
| 2 | Pre-analysis plan frozen; institutional review drafted | Plan committed; commit date recorded as the freeze date |
| 3 | Data assembled and audited, or synthetic design built from a stated model | Data dictionary, hashes and reconciliation table |
| 4 | Primary analysis and diagnostics | Code, tests and results tables |
| 5 | Sensitivity analyses and deviations log | Results tables and log |
| 6 | Paper, defense and reproducibility package | Final document; CI passing |

## Rubric

Each criterion is scored 0 (missing), 1 (present but weak) or 2 (meets the standard). A passing project scores at least 13 of 18 with no zeros. Any causal claim also requires a 2 on identification; with a 1, the findings must be reported as descriptive or associational.

| Criterion | Meets the standard when |
|---|---|
| Question and estimand | The estimand, population, contrast, outcome and horizon are stated in notation before any estimator, with a result that would change the conclusion |
| Pre-registration | The plan was frozen before outcomes were examined, and every deviation is logged and labeled |
| Institutional accuracy | Every claim about a rule is tied to a dated document and section; sources are verified and used, not listed |
| Identification | Assumptions are explicit, the strongest threat is confronted, and post-treatment controls are avoided |
| Data and measurement | Provenance, exclusions and reconciliation are documented; synthetic data are labeled |
| Estimation and inference | The estimator matches the estimand; clustering and dependence are handled at the assignment level |
| Diagnostics and sensitivity | The design's own diagnostics are reported, with at least two pre-registered sensitivity analyses |
| Interpretation and limits | Claims are no stronger than the design; external validity and failure conditions are concrete |
| Reproducibility | Tested code, pinned environment and results regenerated from a clean clone in CI |

## Completion evidence

When the course starts, add a Y2-02 row to the [course tracker](../../../progress/course-tracker.csv) and record the project in the [research log](../../../progress/research-log.md) with links to the frozen plan, the paper, the code and the deviations log. The course's completion gate (see the [course guide](README.md#final-project-and-completion-gate)) is met only when the rubric is passed and the reproducibility package runs in CI.
