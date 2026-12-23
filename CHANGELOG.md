## 2026-12-23: Y1-04 EIA panel accepts the live API's unit spellings

- The EIA state residential panel lab refused every real EIA record: the parser expected "million kilowatt hours" and "cents per kilowatt-hour", while the live API v2 writes "million kilowatthours" and "cents per kilowatthour". `run.py --source public` therefore stopped with a units error on the first state-year, and no real-data results could be produced. Synthetic runs and CI were unaffected because the test fixture used the same wrong spelling.
- Units are now compared after lower-casing and removing spaces and hyphens, so the documented and live spellings both pass while a real change of unit (for example "thousand megawatthours") is still rejected. The fixture now uses the live spellings, and a test covers the variants.

## 2026-12-23: Y2-04 Problem Set 6 review fixes

- Solar ELCC tranches are now measured the standard way: each cumulative solar fleet against the base fleet's reliability, with marginal ELCC as the difference between adjacent totals. The earlier method measured each tranche against the previous tranche's reliability, which overstated the 500 MW cumulative ELCC (93.1 MW instead of 91.5 MW). Marginal ELCC is now 29.4, 22.7, 17.1, 12.8 and 9.5 MW; the Problem Set 6 solutions, the lab README and the problem wording are updated.
- The bisection used for the 0.1 days/year target and for ELCC now returns the side of a step that meets the target, instead of the bracket midpoint, which could land on the side that misses it on small systems. Default-case numbers are unchanged.
- The capacity auction now adds up cleared MW for offers that share a name instead of keeping only the last block.
- Added three tests (25 in the lab). Found by automated review of PR 17.

## 2026-12-23: Y2-04 AC feasibility, model risk, and final project

- Added Y2-04 Problem Set 8 with worked solutions: the Problem Set 2 DC-OPF dispatch re-solved in AC with series resistance and 0.95 power factor loads; what each DC assumption removes; MVA loading, losses, voltages and generator reactive output; marginal loss factors and the loss component of LMP; the cheapest redispatch that restores feasibility and the DC limit that reproduces it; power factor sensitivity; and a two-page model-risk memo with a grading checklist.
- Key results: at the DC dispatch branch 1–2 carries 61.35 MVA against a 60 MVA rating, losses are 1.29 MW, and G2 needs 111 MVA to hold its voltage against a 100 MVA rating. Restoring MVA feasibility costs $78.16/hour more than the DC answer ($25.81 losses, $52.35 redispatch) and corresponds to a DC limit of 97.8% of the rating at 0.95 power factor and 98.5% at unity.
- Added the Y2-04 final project specification: a market design study with a version-specific PJM rule summary, a tested model, sensitivities, an independent check and a reproducibility package, with milestones and a 16-point rubric. The Y2-04 assessment sequence is now drafted end to end; the course stays planned until a learner calibrates it.
- Added a standard-library Newton-Raphson companion lab (12 tests, including a lossless check against the DC flows and energy balance) to CI, the Makefile, site navigation and the project indexes. Updated Y2-04 status, stage 3 and 9 evidence and next step, the Year 2 and course map status, the competency gap note and the learning path exit check.

## 2026-12-23: Y2-04 transmission planning, benefits, and cost allocation

- Added Y2-04 Problem Set 7 with worked solutions: a two-zone system with a congested 300 MW tie and a candidate 600 MW upgrade costing $35 million per year; one block cleared and settled by hand; annual benefits split between production cost savings, avoided outage cost and transfers among load, generators and congestion rent; benefit-cost ratios under gas, wind and load scenarios with an incremental test against a smaller upgrade; and four cost allocation rules with each zone's net position. Problem 6 is a primary-source exercise on FERC Orders 1000 and 1920, PJM's RTEP criteria and Schedule 12, and one recent RTEP project; it gives no answer key.
- Key results: the upgrade saves $47.7 million a year ($41.7 million production cost, $6.0 million avoided outage), a benefit-cost ratio of 1.36, ranging from 0.52 with low gas to 2.48 with high gas. East load saves $197.9 million, about four times the societal benefit, mostly at the expense of East generators and congestion rent; West load loses $27.3 million under every allocation rule. A 450 MW option has a ratio of 1.65, and the last 150 MW of the larger option returns 0.98 in the base case.
- Added a standard-library companion lab (13 tests, including the surplus identity in every scenario) to CI, the Makefile, site navigation and the project index. Updated the Y2-04 status, stage 8 evidence and next steps, the Year 2 and course map status, the competency gap note, and the Y2-04 exit check on the learning path. Y2-04 remains planned.

## 2026-12-23: Y2-04 resource adequacy, accreditation, and capacity mechanisms

- Added Y2-04 Problem Set 6 with worked solutions: a three-unit capacity outage table done by hand, LOLP and unserved energy, and why a UCAP check misses tail risk; reliability of a synthetic 18-unit, 1,250 MW fleet; the first-order condition LOLH = CONE / VOLL and the value of lost load implied by a one-day-in-ten-years standard; load-carrying ELCC for a lumpy unit against small units and for five solar tranches; and a capacity auction on a stylized sloped demand curve. Problem 6 is a primary-source exercise on PJM's capacity market manual, VRR curve, ELCC accreditation and latest auction results; it gives no answer key.
- Key results: the base fleet has LOLE 0.478 days/year and needs 78.0 MW of perfect capacity to reach 0.1; at CONE $120,000/MW-year and VOLL $10,000/MWh the optimum instead retires 118.3 MW, and the standard is optimal only at a VOLL of about $478,000/MWh. One 150 MW unit and five 30 MW units have the same 141 MW UCAP but ELCCs of 113.7 and 138.1 MW. Marginal solar ELCC falls from 29.4% to 9.9% over five 100 MW tranches. Without new entry, 30 MW of demand response lowers annual capacity payments by $7.7 million.
- Added a standard-library companion lab (22 tests, including brute-force checks of the outage table) to CI, the Makefile, site navigation and project indexes.
- Added a pull-request check that runs the strict documentation build, so a broken page or link fails before merge instead of at deploy. Updated the Y2-04 status, stage 7 evidence and next step (transmission planning), the Year 2 and course map status, the competency gap note, and the Y2-04 exit check on the learning path. Y2-04 remains planned.

## 2026-12-04: Generic utility labels

- Replaced utility names with generic labels across course problem sets, worked solutions, labs, the capstone and resources. The focal utility is EDC-01; the capstone's 11 EDCs are EDC-01 to EDC-11, numbered by 2023 request count. Every count, share, rank and test value is unchanged.
- Renamed the capstone's focal-utility output fields to `focal_edc_*` and added a test that the panel holds only generic codes.
- Removed tariff links and docket numbers that would name the utility; the problem sets keep the public dates, paragraph numbers and figures they need.

## 2026-12-04: Utility-specific casebook and pipelines moved out of this repository

- Moved the Pennsylvania DER interconnection casebook, the EIA-861 extraction and audit pipelines, the PJM distribution DER research proposal and their two EIA-861 workflows to a separate private repository. They are no longer published on this site.
- Moved the 11-EDC PUC interconnection extract into the Pennsylvania distribution interconnection capstone folder, which now owns it; the capstone's default input, provenance path and tests are updated.
- Y1-04 LAB2 is now the EIA state residential electricity panel (same 5 hours; the 40-hour total is unchanged). Y1-03 Problem Set 6 points to the capstone extract and asks for any single-EDC table to be transcribed from the PUC report.
- Repointed or removed every link to the moved material in course pages, the learning path, the competency framework, project and research indexes, the home page and site navigation. Fixed a broken line in the utility regulatory economics lab index.

## 2026-12-04: Y2-04 market power, pivotal suppliers, and mitigation

- Added Y2-04 Problem Set 5 with worked solutions: a synthetic five-owner, eight-unit stack used for HHI, residual supply and pivotal tests (single and joint), physical and economic withholding at peak and shoulder demand, cost-based mitigation, conduct-and-impact triggers, and a Cournot duopoly with the Lerner identity, welfare decomposition and a forward-contract case. Problem 6 is a primary-source exercise on the PJM market monitor's State of the Market report and the governing three-pivotal-supplier language; it asks for documents, versions and page references and gives no answer key.
- Key results: a pivotal owner offering at the cap earns 784,000 against 30,000 at cost, and mitigation restores the competitive outcome; at shoulder demand no owner is pivotal, yet withholding one unit still raises the owner's profit by a third, which a structural screen does not detect. Cournot deadweight loss is 91,250, split 30,000 production inefficiency and 61,250 allocative loss; a 1,500 MW forward position lowers the price from 45 to 40.
- Added a tested companion lab (22 tests) to CI, the Makefile, site navigation and project indexes. Updated the Y2-04 status, stage 6 evidence and next step (resource adequacy), the Year 2 and course map status, the competency gap note, and the Y2-04 exit check on the learning path. Y2-04 remains planned.

## 2026-12-04: Learning path page and Year 3 scope

- Added a Learning path page as the site's first navigation item: a flow diagram of the whole program, a stage table with prerequisites, hours, weeks at 4 hours per week and status, and a short exit check for every stage from orientation through the Year 2 synthesis. Hours come from the Year 1 study plan and the Year 2 course guides; the page records no learner progress.
- Scoped Year 3 as three roadmap-stage courses (climate economics and policy evaluation; grid integration; energy institutions, security, and industrial policy), each tied to the existing labs it can reuse. No readings, assignments or workload baseline are claimed yet.
- Listed the author's separate public research repositories as optional applied companions by stage, marked as independent and not course materials.
- Replaced the home page's duplicated link list with one route table; linked the learning path from the README, getting started, learning guide, curriculum map and roadmap.
- Put Y2-03 and Y2-04 navigation into the same problem set and solutions structure as the other courses; added the software setup guide, research log, annual review template and OLS data dictionary to navigation.
- Added Mermaid diagram support to the site build.
- Synchronized the Makefile with the CI matrix: the utility regulatory economics, unit commitment and three-bus DC-OPF labs were tested in CI but missing from `make test`.

## 2026-12-01: Y1-04 EIA state residential panel lab

- Added a tested end-to-end econometrics lab on a state-year panel of residential electricity use and average price: scripted EIA Open Data API v2 acquisition (key read from `EIA_API_KEY`, raw pages cached with SHA-256 manifest, never committed), a parser that drops national and census-division aggregates and keeps missing values missing, and a data audit run before any model.
- Estimates pooled, year fixed-effects (main associational estimand) and two-way fixed-effects OLS with conventional, HC3 and state-clustered standard errors, plus Breusch-Pagan, RESET, Jarque-Bera, residual autocorrelation, influence, leave-one-state-out, weighting and split-period checks, and state-grouped cross-validation.
- Tests and CI use a seeded synthetic panel with a known causal elasticity (-0.150) and a hand-made API-shaped fixture, with no network access. On the synthetic panel the year-FE estimate is -0.401 and the two-way FE estimate is -0.221, so the lab shows precise associations that are not the elasticity. No real EIA results are reported yet.
- Added the lab to CI, the Makefile, site navigation, project indexes and Y1-04 as an optional extension outside the 40-hour total. Addresses issue #4.

## 2026-12-01 - Y1-02 market-design sequence

- Added a tested lab that extends the Y1-02 single-node dispatch LP one feature at a time: carbon pass-through (equal to the marginal unit's emissions rate, 0.10 then 0.90 USD/MWh per USD/t), demand response in the clearing (full-LMP payment with a 45 USD/MWh retail rate over-reduces by 100 MW and loses 3,000 USD/h; LMP minus retail rate restores the efficient result), and energy/reserve co-optimization with an ORDC over 365 representative days.
- Step 3 compares energy-only, fixed-requirement and ORDC designs: the peaker's missing money is 80,000, 32,400 and 12,163 USD/MW-yr, and consumer totals are identical once a capacity price closes the gap, with the derivation and the sensitivity cases that break the equivalence. Storage cleared inside the market cuts the peak-day price from 3,819 to 122 USD/MWh and earns about one forty-second of the price-taker estimate; a two-zone case makes carbon pass-through and congestion rent locational.
- The merit-order-dispatch lab stays the verified benchmark: its four README cases are re-solved with its own code and reproduced exactly. 47 tests check hand-worked cases, LMPs against finite differences, KKT identities, and revenue reconciliation. Added to CI, the Makefile, site navigation, project indexes and Y1-02 as an optional extension outside the 35-hour total. Addresses issue #2; Y1-02 completion status is unchanged.

## 2026-12-01: Y1-01 DER interconnection screens beyond voltage and thermal

- Added a tested lab that runs four distribution DER screens on the radial lab's synthetic feeder with the merged Newton-Raphson solver: three-phase fault contribution (inverter at 1.2 or 1.1 times rated current versus a synchronous machine, 10% threshold, breaker desensitization and lateral back-feed), rapid voltage change on sudden loss of full output against 3% and 5% limits, the 15%-of-peak and 100%-of-minimum-load screens against the AC reverse-flow onset, and the IEEE 1547-2018 Category B default volt-var curve solved inside the AC power flow by a damped fixed-point iteration with a hand-checked loop gain.
- Results: a 500 kVA synchronous DER fails the 10% fault screen on the 4.16 kV base (34% of PCC fault current) while an inverter passes (8%); the 3% RVC limit binds at 270 kW on that base at minimum load, well below the 540 kW steady-state limit; the 15% rule admits reverse flow whenever minimum load is below 15% of peak; volt-var recovers 110 kW of voltage-limited capacity at 4.16 kV but lowers thermal headroom and does nothing at 12.47 kV.
- Added the lab to CI, the Makefile, site navigation, project indexes and Y1-01 as optional extension EXT2 outside the 42-hour total. Y1-01 completion status is unchanged.

## 2026-11-30 — Y1-01 AC power flow and matched check of the radial screen

- Added a tested Newton-Raphson AC power-flow lab (polar Jacobian, PV/PQ/slack buses, pi-equivalent branches) with a Gauss-Seidel cross-check and a DC comparison on a synthetic three-bus case.
- Re-solved the radial DER screen's own synthetic feeder with full AC across a DER sweep. At 12.47 kV both models put first violation at 900 kW (thermal); at 4.16 kV the screen says 720 kW and AC says 760 kW (overvoltage); DER reactive absorption changes the AC answer in opposite directions on the two feeders.
- Added the lab to CI, the Makefile, site navigation, project indexes and Y1-01 as an optional extension outside the 42-hour total. Addresses the power-flow and validation parts of issue #1; Y1-01 completion status is unchanged.

## 2026-11-23 — Y2-04 unit commitment and nonconvex dispatch

- Added Problem Set 4 and worked solutions covering mixed-integer commitment, startup/no-load costs, LP relaxation, integrality gap, and uplift/nonconvex pricing.
- Added a tested SciPy/HiGHS two-period unit-commitment model with startup logic, commitment-linked minimum/maximum output, cost reconciliation, LP relaxation, and sensitivity cases.
- Added the project to Python CI, site navigation, and the energy-economics learning path. Y2-04 remains planned; market-power, resource-adequacy, transmission planning, and PJM-specific analysis remain incomplete.

## 2026-11-23 — Y2-04 reserve co-optimization assessment

- Added Problem Set 3 and worked solutions on joint energy/upward-reserve procurement, KKT conditions, energy and reserve duals, generator capacity opportunity costs, and finite-difference validation.
- Added a sequential-versus-joint procurement case with a hand-checked $520 per-hour cost difference, demonstrating why capacity opportunity costs can change dispatch.
- Linked the assignment to the existing tested energy/reserve LP, updated Y2-04 learning evidence, course navigation, and competency status. Y2-04 remains planned pending the remaining market-design modules.

## 2026-11-23 — Y2-04 network-constrained dispatch and DC-OPF validation

- Added Y2-04 Problem Set 2 and worked solutions for a three-bus meshed DC-OPF, including nodal balance, branch flow, LMP, congestion shadow values, and finite-difference checks.
- Added a SciPy/HiGHS implementation with automated benchmark tests for dispatch, angles, branch flows, nodal prices, line shadow values, demand perturbations, and line-limit relaxation.
- Added the computational lab to CI, project indexes, course navigation, and the Y2-04 guide. The course remains planned pending AC/security, unit commitment, reserves, market power, resource adequacy, and a current PJM case.

## 2026-11-23 — Y2-04 three-bus DC-OPF and LMP model

- Added Problem Set 2 with a fully specified three-bus DC-OPF, nodal balance equations, line constraints, LMP interpretation, and finite-difference checks.
- Added a SciPy/HiGHS computational lab with benchmark dispatch, angles, flows, nodal prices, line shadow values, and automated tests for the primal solution, independent nodal balances, branch limits, and dual sensitivities.
- Added the lab to the power-systems learning path, project index, CI matrix, and site navigation. Updated Y2-04 course maturity and competency records.
- Y2-04 remains planned. The AC/security-constrained, unit-commitment, reserve, market-power, capacity, and PJM-specific components remain incomplete.

## 2026-11-23 — Y2-04 economic dispatch and duality assessment

- Started the Y2-04 assessment sequence with a graduate-level dispatch LP, explicit Lagrangian/KKT derivation, capacity shadow prices, finite-difference validation, scarcity boundary, and a bridge to network-constrained LMPs.
- Added worked solutions with hand-checked dispatch costs and sensitivities, linked the assignment to existing congestion and reserve-co-optimization labs, and published navigation.
- Updated Year 2 and competency status. Y2-04 remains planned; one assignment does not constitute a complete course.

## 2026-11-23 — Y2-03 assessment architecture and course reconciliation

- Added an explicit five-assessment grading architecture: PS1–PS4 at 15% each and the Pennsylvania investment case at 40%, totaling 100%.
- Reconciled the final memo length to the Pennsylvania case specification and added direct links between the computational model, course assignments, and public DER casebook.
- Kept the course marked planned; a passing automated test suite does not substitute for independent academic review or learner mastery.

## 2026-11-23 — Y2-03 Pennsylvania investment case and computational model

- Added Problem Set 5: a public-record Pennsylvania distribution investment and DER integration case, with a detailed assessment guide and explicit source-status, jurisdiction, engineering-need, cost-allocation, and risk-allocation requirements.
- Added a standard-library Python companion for class cost allocation, three-part tariff calculations, representative bills, simplified regulatory-lag/savings-sharing comparisons, annuity factors, NPV, and discrete-state expected NPV.
- Added unit tests for pool and tariff reconciliation, benchmark bills, incentive calculations, NPV results, and invalid inputs. Added comparative volumetric-only, fixed-plus-volumetric, and three-part tariff calculations with revenue reconciliation. Added the model to the Python CI matrix and site/project indexes.
- Reconciled Y2-03 course guide, Year 2 overview, course map, and competency framework. The course remains planned pending independent review and an integrated final synthesis.

## 2026-11-23 — Y2-03 regulatory incentives and capital budgeting

- Added Problem Set 3 on regulatory lag, cost-of-service resets, earnings sharing, formula rates, revenue decoupling, performance-based regulation, and service-quality safeguards, with worked solutions.
- Added Problem Set 4 on utility capital budgeting under uncertainty, NPV and sensitivity, scenario-weighted benefits, utility/customer/societal perspectives, real options, and prudence/risk allocation, with worked solutions.
- Reconciled the Y2-03 guide, Year 2 overview, competency framework, course map, and site navigation. The course remains planned pending the Pennsylvania applied case and computational synthesis.
- Checked the scenario-weighted NPV arithmetic independently and corrected the expected-value result.

## 2026-11-23 — Year 2 utility cost allocation and rate design

- Added Y2-03 Problem Set 2 and worked solutions covering class cost allocation, customer/demand/energy functional pools, three-part tariff construction, representative bill calculations, alternative rate designs, cost-causation judgment, and regulatory evidence hierarchy.
- Included full class-level revenue reconciliation and explicitly separated allocated cost responsibility, tariff billing determinants, and individual customer bill impacts.
- Updated the course guide and published navigation. Y2-03 remains planned; regulatory-incentive, capital-budgeting, and Pennsylvania applied-case assessments are still outstanding.

## 2026-11-23 — Pennsylvania settlement cross-reference correction

- Reconciled the rate-case settlement references across the casebook, public-data feasibility assessment, and Year 1 assignments.
- The operative settlement body labels the DER Orchestration Plan stakeholder commitment paragraph 119 and the BTM non-exporting battery review paragraph 124. Appendix D contains off-by-one cross-references to paragraphs 118 and 123, respectively.
- Corrected materials now identify the operative body paragraphs and preserve the Appendix D discrepancy as a source-quality note rather than repeating the erroneous numbering.

## 2026-11-23 — Guided project learning paths

- Added subject-area project indexes for power systems, energy economics, econometrics, and policy/infrastructure.
- Each index gives a recommended progression, prerequisites, course connections, and model/evidence boundaries so learners can select the next project without navigating a flat catalogue.
- Added the four indexes to MkDocs navigation and linked them from the main project hub.

## 2026-11-23 — Computational model correctness and validation

- Corrected the frequency-response model's custom-inertia disturbance scaling, exposed model parameters in the CLI, and fixed explicit-Euler integration of a final partial step. Added regression tests for parameter consistency, fractional durations, and nonfinite inputs.
- Corrected DC power-flow per-branch thermal-limit reporting and added finite/positive validation for model inputs. Regression tests cover invalid injections, reactances, base values, and ratings.
- Strengthened radial feeder validation for tree topology, finite nonnegative loads, finite branch parameters, DER inputs, and sweep controls.
- Added project records to the frequency-response and radial feeder pages and documented the implementation audit.
- Verified all 21 Python project and casebook-analysis CI jobs passed on code commit `6f07d95`; subsequent changes in this pass were documentation-only. Strict MkDocs build and GitHub Pages deployment passed on commit `b90b71f`.

## 2026-11-23 — Curriculum structure, course sequencing, and learner experience

- Standardized the four active Year 1 course guides around a consistent structure: course identity/status, prerequisites, planned hours, position in sequence, observable outcomes, learning sequence, core materials, required assessments, final project, completion gate, and next step.
- Reconciled Year 1 workload across the course guides, course tracker, assessment tracker, course map, and study plan: 168 planned course hours plus a 25-hour integration-project baseline. Clarified the combined 140–182 hour course range and realistic 3–5 hour weekly calendar.
- Replaced the Year 1 quantitative-methods Problem Set 2, which had prematurely required panel/DID/time-series methods, with a foundational multiple-regression, functional-form, diagnostics, and prediction assignment. Advanced causal estimators remain in Year 2; the EIA-861 assignment retains research-design critique without requiring a DID estimate.
- Assigned stable Y2-01 through Y2-04 course IDs and aligned the Year 2 guide, curriculum map, roadmap, competency framework, homepage links, and MkDocs navigation.
- Clarified that Year 2 is a flexible 195–250 hour advanced-study stage, taken in sequential blocks within the overall 3–5 hour weekly budget rather than as concurrent courses.
- Added the initial Y2-03 infrastructure economics course guide and revenue-requirement problem set; explicitly marked the remaining assessment sequence as incomplete.
- Added the Y2-04 electricity market design and optimization course specification and explicitly marked it roadmap-stage, with no active assessments yet.
- Strengthened the shared course template and Year 2 completion gates; updated the competency gap register to reflect actual course maturity rather than planned work as completed.
- Checked 136 relative links across the revised course and curriculum pages; no broken targets were found in that scan.

## 2026-11-23 — Year 1 technical audit and energy/reserve co-optimization

- Audited selected Year 1 worked solutions for arithmetic, sign conventions, primal feasibility, active constraints, and marginal-value interpretation.
- Corrected the Y1-03 two-node congestion exercise to avoid simultaneous line and generator-capacity degeneracy; aligned its worked solution and nodal-price explanation.
- Corrected the Y1-03 reserve co-optimization objective arithmetic and moved the teaching benchmark from a dual-degenerate 150 MW demand point to a 160 MW point with locally stable dual values.
- Corrected Y1-02 demand-response marginal substitution and clarified that the stated 200 MW capability limit is nonbinding when only 100 MW is economic.
- Corrected the Y1-01 DC power-flow net-flow explanation and organized all five Y1-01 problem sets and solutions in a single course table.
- Added a SciPy/HiGHS energy and operating-reserve co-optimization lab with primal, dual, capacity-shadow-value, finite-difference, alternative-offer, and input-validation tests.
- Added the lab to the project index, course guide, Makefile, Python CI matrix, and MkDocs navigation.
- Added the lab to the Year 1 assessment tracker and increased the planned Year 1 course-work baseline from 165 to 168 hours (plus the separate 20–30 hour integration project).
- Added an internal Year 1 technical quality review documenting verified calculations, corrections, model safeguards, and remaining audit scope.

## 2026-11-23 — Spatial interference and dynamic error models

- Added Problem Set 7 and worked solutions on network exposure mappings, direct and spillover estimands, two-stage randomized saturation designs, reflection, interference in difference-in-differences, and the distinction between spatial error dependence and causal spillovers.
- Extended the interrupted-time-series lab to compare segmented OLS with HAC covariance against feasible GLS with AR(1) errors; added raw and whitened residual diagnostics, model-risk interpretation, and deterministic regression tests.
- Clarified that HAC changes covariance estimates but does not remove serial correlation, and that parametric AR(1) GLS introduces additional error-process assumptions.
- Integrated the new assessment into course guidance and MkDocs navigation.

## 2026-11-23 — Time-series interventions and dynamic econometrics

- Added Problem Set 6 and worked solutions on segmented regression, level and slope estimands, serial correlation, Newey–West HAC inference, unit roots, cointegration, error-correction models, forecast validation, and structural-break testing.
- Added a reproducible synthetic monthly interrupted-time-series lab with AR(1) disturbances, HAC covariance estimation, Ljung–Box residual diagnostics, bandwidth sensitivity, and placebo intervention dates.
- Explicitly separated descriptive intervention gaps, predictive performance, and causal effects; documented that HAC inference does not solve confounding or counterfactual validity.
- Integrated the assessment and lab into the econometrics course, MkDocs navigation, project index, Makefile, and Python CI.

## 2026-11-23 — Synthetic control and comparative case studies

- Added Problem Set 5 and worked solutions on convex-hull geometry, simplex-constrained weights, predictor balance, pre-fit diagnostics, in-space placebo comparisons, donor-pool design, augmented methods, and inference limitations.
- Added a reproducible NumPy/SciPy synthetic-control lab with pre-period-only weight fitting, known data-generating weights, treatment-gap outputs, placebo RMSPE ratios, fit eligibility flags, and deterministic tests.
- Explicitly labeled the dataset synthetic and the placebo rank descriptive rather than a design-based randomization p-value.
- Integrated the assessment and lab into the econometrics course, MkDocs navigation, project index, Makefile, and Python CI.

# Changelog

## 2026-11-22 — Queueing theory and interconnection process capacity
- Added an optional advanced-mathematics extension on M/M/1, M/M/c, and M/G/1 queues, Erlang-C, Pollaczek–Khinchine, Little's Law, service-time variability, utilization-driven delay, staffing trade-offs, multi-stage process models, and empirical identification limits.
- Added a standard-library analytical and discrete-event simulation lab with exact Erlang-C regression checks, fixed-seed simulation, stability validation, and arrival-rate/staffing sensitivity.
- Added a timestamp-level data specification and twelve-item queueing model-risk register covering arrival/service assumptions, reviewer pooling, rework, censoring, policy changes, and arbitrary delay penalties.
- Explicitly labeled all queue parameters and waiting-cost coefficients as synthetic; no utility staffing or application-delay estimates are inferred.
- Integrated the extension into Year 2 course navigation, project index, Makefile, and Python CI.


## 2026-11-22 — Quantitative methods department integration
- Linked the graduate econometrics course and its randomized, DID, and competing-risk computational companions from the department competency framework.


## 2026-11-22 — Instrumental variables and regression discontinuity assessment
- Added Problem Set 4 and worked solutions on Wald/LATE, 2SLS, weak instruments, exclusion restrictions, sharp/fuzzy RD, manipulation, and threshold validity.
- Explicitly distinguished descriptive reporting thresholds from legal/program treatment-assignment rules.
- Integrated the assignment into the graduate econometrics course and MkDocs navigation.


## 2026-11-22 — Staggered-adoption DID computational lab
- Added a transparent 2×2 DID contrast and cohort-time ATT estimator using never-treated controls and cohort-specific pre-treatment baselines.
- Added a synthetic staggered-adoption panel with heterogeneous effects, unit tests, and explicit limitations on balance, controls, inference, and parallel trends.
- Integrated the lab into Makefile, CI, project index, and graduate econometrics course.


## 2026-11-22 — Panel data and difference-in-differences assessment
- Added Problem Set 3 and worked solutions on 2×2 DID, parallel-trends violations, event-study specifications, staggered adoption, heterogeneous effects, TWFE weighting, and small-cluster inference.
- Applied the design critique to Pennsylvania's 2023–2025 pre-policy aggregate panel and documented why it cannot estimate a 2026 treatment effect.


## 2026-11-22 — Energy policy pre-analysis plan template
- Added a pre-analysis plan template covering estimands, assignment, treatment timing, outcomes, identification, inference, censoring, power, robustness, model risk, and deviations.
- Linked the template to the graduate econometrics course to reinforce design-first empirical practice.


## 2026-11-22 — Randomized experiment reproducibility outputs
- Documented fixed-seed synthetic example outputs for the randomized experiments lab so users can verify the CLI run without treating the simulation as empirical evidence.


## 2026-11-22 — Randomized experiments computational lab
- Added a standard-library implementation of complete randomization, difference-in-means ITT, Neyman standard errors, Monte Carlo Fisher randomization inference, MDE, and cluster design effects.
- Added deterministic unit tests and a synthetic smoke example; explicitly documented the sharp-null, assignment-mechanism, and cluster-design limitations.
- Integrated the lab into Makefile, CI, project index, and graduate econometrics course.


## 2026-11-22 — Randomized experiments and power assessment
- Added Problem Set 2 and worked solutions covering ITT, Neyman standard errors, regression adjustment, treatment-effect heterogeneity, randomized encouragement/LATE, MDE and power, cluster design effects, interference, and pre-analysis plans.
- Integrated the assignment into the graduate econometrics course and site navigation.


## 2026-11-22 — Year 2 program integration
- Integrated graduate econometrics and causal research design into the Year 2 roadmap and program learning outcomes.


## 2026-11-22 — Causal inference literature expansion
- Added potential-outcomes, target-trial, staggered difference-in-differences, event-study, regression-discontinuity, and synthetic-control references to the Year 2 core reading list.
- Linked the expanded reading list to the graduate econometrics course.


## 2026-11-22 — Graduate econometrics and causal inference course
- Added a Year 2 graduate course spanning potential outcomes, randomized experiments, panel methods, difference-in-differences, IV, RD, synthetic controls, survival analysis, time series, and interference.
- Added Problem Set 1 and worked solutions on estimands, selection bias, conditional independence, DAGs, randomized encouragement, and feeder-level interference.
- Connected the course to the Pennsylvania DER interconnection capstone and competing-risks methods lab.


## 2026-11-22 — Advanced mathematics pacing plan
- Added a 24–30 week paced schedule for Problem Sets 1–9, capstone implementation, validation, and defense.
- Explicitly preserves the 2–3 hour weekly target within the overall 3–5 hour program budget; extensions shift later blocks rather than increasing weekly load.


## 2026-11-22 — Competing-risks estimator validation
- Extended the survival methods lab with deterministic exponential competing-risk cohort simulation, closed-form cause-specific cumulative incidence, and step-curve evaluation.
- Added a 20,000-record seeded Monte Carlo test that checks Aalen-Johansen and Kaplan-Meier net-risk estimates against their respective analytic targets.
- Added validation for simulation inputs and retained the explicit distinction between observed cumulative incidence and hypothetical net approval risk.


## 2026-11-22 — Competing-risks literature integration
- Added foundational Aalen-Johansen, Putter-Fiocco-Geskus, Fine-Gray, and Gray references to the methods lab and core reading list.
- Distinguished the nonparametric estimator implemented in the lab from regression methods that remain outside its scope.


## 2026-11-22 — Capstone measurement and model-risk controls
- Added a field-level data dictionary documenting units, source table provenance, comparability breaks, missingness, and prohibited inferences for the 33-row PA EDC panel.
- Added a ten-item model-risk register covering engineering approximation, policy exposure, project selection, censoring, correlated uncertainty, input validity, and synthetic parameter misuse.


## 2026-11-22 — Capstone publication and defense templates
- Added structured templates for the 6,000–8,000 word research paper, two-page policy brief, oral defense, and reproducibility checklist.
- Added an evidence classification framework to prevent descriptive results, provisional interpretation, and proposed recommendations from being conflated.


## 2026-11-22 — Application-level interconnection evaluation protocol
- Added a relational event-history data specification for DER applications, review episodes, policy regimes, feeder snapshots, and network upgrades.
- Defined outcomes, time origins, censoring, competing events, target-trial elements, causal structure, statistical method selection, and privacy/data-quality safeguards.
- Explicitly separated tariff applicability, tariff document effective dates, and DER Management Program implementation milestones.
- Linked the protocol to the Pennsylvania casebook, capstone, and published research navigation.


## 2026-11-22 — Competing-risks survival methods lab
- Added standard-library Kaplan-Meier net-approval and Aalen-Johansen cause-specific cumulative-incidence estimators for a synthetic interconnection cohort.
- Added tests for tied events, right censoring, competing risks, probability-mass conservation, and the difference between net risk and observed cumulative incidence.
- Linked the methods lab to the Pennsylvania interconnection capstone and integrated it into Makefile, CI, and MkDocs navigation.


## 2026-11-22 — Integrated doctoral research design capstone
- Added Problem Set 9 and a detailed assessment guide integrating empirical data validation, causal identification, distribution network equations, two-stage stochastic and robust investment, dual interpretation, numerical verification, and regulatory institutions.
- Connected the assessment to the public Pennsylvania EDC interconnection capstone and documented a strict rubric that rejects unsupported causal claims or invalid physical formulations.
- Integrated the capstone into the advanced mathematics course, Year 2 evidence plan, and MkDocs navigation.


## 2026-11-22 — Pennsylvania distribution interconnection research capstone
- Added a reproducible 11-EDC, 2023–2025 PUC request-count analysis using the existing casebook source dataset without duplicating the raw data.
- Added balanced-panel and statewide reconciliation checks, focal-EDC (EDC-01) peer rank/share, request-count concentration, top-three share, year-over-year changes, and the 2025 >=500 kW review-level composition.
- Added explicit measurement and identification limits: request counts are not outcomes or rates; the request-count HHI is not market power; aggregate annual data do not identify causal effects.
- Added tests, a standalone CLI, Makefile and CI integration, and the published project index.


## 2026-11-22 — Stochastic and robust capacity-planning lab
- Added SciPy/HiGHS linear-programming formulations for two-stage stochastic capacity procurement, deterministic expected-value benchmarking, wait-and-see information value, and min-max robust capacity planning.
- Added unit tests for the 80 MW stochastic optimum, 104 MW expected-value decision, 120 MW robust decision, $312 value of the stochastic solution, and $600 expected value of perfect information.
- Integrated the lab into the project index, Year 2 computational companions, Makefile, Python CI matrix, and MkDocs navigation. All parameters and outputs are explicitly synthetic.


## 2026-11-22 — Stochastic and robust optimization assessment
- Added Problem Set 8 and worked solutions on two-stage stochastic capacity planning, expected-value and wait-and-see comparisons, VSS/EVPI, budgeted uncertainty, chance constraints, CVaR, and nonanticipativity.
- Added SIAM references for stochastic programming and robust optimization to the course and core reading list.
- Integrated the assignment into the advanced mathematics course sequence and MkDocs navigation.


## 2026-11-22 — Graph theory and network-flow resilience
- Added Problem Set 7 and worked solutions on incidence matrices, cycle spaces, graph Laplacians, maximum flow/minimum cut, connectivity, contingencies, and the limits of graph-based power-system screening.
- Added a standard-library Edmonds-Karp lab with arc-flow outputs, residual-reachable minimum-cut certificates, contingency experiments, and unit tests.
- Integrated the assignment and lab into the Year 2 course guide, project index, Makefile, Python CI matrix, and MkDocs navigation.
- Explicitly separated structural connectivity and abstract transfer bounds from AC/DC electrical feasibility and operational N-1 security.


## 2026-11-22 — Numerical optimization assessment
- Added a sixth advanced-mathematics problem set with worked solutions on gradient descent, strong convexity, Newton updates, Armijo line search, scaling and preconditioning, least-squares conditioning, and solver diagnostics.
- Integrated the assignment into the Year 2 course sequence and MkDocs navigation. Emphasis is on deriving convergence conditions and distinguishing solver termination from optimality and model validity.


## 2026-11-22 — Stochastic adequacy simulation lab
- Added a standard-library-only Monte Carlo resource-adequacy screening model with persistent two-state weather regimes and a repairable generation outage block.
- Added deterministic seeded simulation, annual LOLE/EUE distributions, cross-year sampling-error summaries, parameter validation, and unit tests.
- Connected the lab to the probability/stochastic-processes assignment, project index, MkDocs navigation, Makefile, and Python CI matrix.
- Documented that the model is synthetic and omits weather-load dependence, spatial correlation, transmission, storage, demand response, and common-cause failures; its outputs are not PJM or utility reliability metrics.


## 2026-11-22 — Probability and stochastic-process foundations
- Added a fifth advanced-mathematics problem set and worked solutions covering covariance in net-load uncertainty, conditional probability, Poisson outage arrivals, Markov weather regimes, chance-constrained reserve sizing, and Monte Carlo precision.
- Added the assignment to the Year 2 course sequence and published navigation.
- Emphasized model-risk distinctions: stochastic sampling error is not model validity, a one-hour chance constraint is not a system-wide adequacy guarantee, and event counts do not alone measure customer reliability.


## 2026-11-21 — Planned advanced mathematics sequence
- Added a reproducible frequency-response state-space lab with eigenvalue calculations, analytical steady-state response, RK4 integration, explicit-Euler stability bounds, and unit tests; added it to the CI test matrix and research project index. The model uses synthetic normalized inputs and explicitly disclaims operational-security use.
- Added four assessed advanced-mathematics problem sets with worked solutions: matrix analysis and network structure; multivariable calculus and local models; constrained optimization, KKT conditions and electricity-market duality; and differential equations, state-space dynamics and numerical stability.
- Added mathematical derivations that connect abstract results to three-bus network equations, nonlinear model linearization, economic dispatch shadow prices, storage dynamics, and frequency-response stability. Corrected and checked the Taylor approximation numerical comparison in the calculus solutions.

- Added a dedicated Year 2 course in Advanced Mathematical Methods for Energy Systems and Infrastructure Research, explicitly marked as planned rather than part of the current Year 1 workload.
- Specified a two-semester modular sequence covering proof techniques, matrix analysis, multivariable calculus, real-analysis foundations, differential equations, dynamical systems, probability and stochastic processes, convex analysis, KKT conditions, duality, numerical optimization, graph theory, and stochastic/robust optimization.
- Connected every mathematical block to energy-system applications including power flow, OPF, dispatch, storage, reliability, DER planning, congestion, and infrastructure investment.
- Added prerequisite diagnostics, assessment standards, capstone directions, and graduate-level references including MIT OpenCourseWare benchmarks.
- Integrated the course into the Year 2 roadmap, quantitative-methods department, prerequisites, reading list, and site navigation without increasing the planned 3–5 hour/week workload.


## 2026-11-21 — Pennsylvania interconnection outcomes and respondent-frame audit

- Validated the corrected EIA-861 Pennsylvania extraction: 249 utility-year rows, 33 EIA IDs, zero duplicate year/ID keys, zero invalid rows, and 17 IDs observed in all 11 years; TPO worksheets and adjustment rows are explicitly excluded and logged.
- Added annual EIA respondent-frame linkage for 2016–2025 to capture short-form status, ownership, and net-metering schedule participation, with unmatched/duplicate IDs retained as audit findings.
- Resolved the major FirstEnergy EIA respondent discontinuity against its 2023 Form 10-K: Pennsylvania operating companies consolidated into FE PA effective 2024-01-01. Documented why EIA respondent IDs and legacy PUC service-territory series must not be treated as a one-to-one panel.
- Added the Pennsylvania PUC 2023–2025 Net-Metering and Interconnection Report as the primary public interconnection-outcome source, including structured request counts for all 11 EDC service territories and detailed metrics for the focal EDC.
- Added reproducible peer-ranking and focal-EDC descriptive scripts with unit tests; all EDC review-level counts reconcile to published statewide totals and the focal EDC ranks first in request volume in all three reporting years.
- Flagged the focal EDC's 2025 status-table discrepancy: status categories are 357 below submitted requests, and the reported Completed field includes pending-EDC cases. CI tests ensure this issue is exposed rather than silently normalized.
- Added a Y1-03 empirical problem set and worked solutions on PUC interconnection outcomes, stock/flow distinctions, review-level counts, status reconciliation, policy timing, and causal-identification requirements.
- Identified and documented conflicting Level 3 capacity thresholds in the PUC report and 52 Pa. Code §§ 75.34(3) and 75.39(a); added the relevant code sections to the primary-source register and the assignment.
- Revised the public-data research design: PUC EDC service territories are the preferred unit for interconnection-process analysis; EIA-861 is complementary for cumulative utility-level adoption and other indicators.

## 2026-11-21 — EIA-861 schedule population correction

- Inspected the first Pennsylvania peer-panel artifact and found that TPO schedules and administrative adjustment rows were being counted alongside EDC utility respondents.
- Tightened extraction to exclude TPO worksheets and adjustment rows (including EIA ID 99999), while recording exclusions in the annual manifests.
- Expanded unit tests to cover duplicate TPO representations and administrative adjustment rows. The Pennsylvania peer panel remains a raw coverage audit until utility IDs, service territories, form status, and annual field definitions are reconciled.


## 2026-11-21 — PJM capacity-market source refresh

- Added Peter Cramton's 2017 electricity-market-design article to the core reading list.
- Verified the current PJM capacity/resource-adequacy manual sequence: Manual 18 Rev. 63 (effective 2026-09-24), Manual 20A Rev. 3 (effective 2026-06-24), and Manual 21B Rev. 06 (effective 2026-11-18).
- Explicitly marked Manuals 20 and 21A as retired in the curriculum's source guidance and updated Y1-03 Problem Set 5 to require current, revision-specific citations.


## 2026-11-21 — Pennsylvania EIA-861 peer-panel audit

- Added a raw utility-year coverage and respondent-identity audit for Pennsylvania EIA-861 net-metering rows.
- The audit reports annual utility-ID coverage, missing years, duplicate year/utility keys, respondent-name variants, and invalid/out-of-range records.
- Integrated the audit into the historical EIA-861 workflow and artifact bundle; added unit tests and documented that the output is not a harmonized panel or causal dataset.


## 2026-11-21 — Advanced electricity-market design

- Added a graduate-level Y1-03 problem set on scarcity pricing, energy and operating-reserve co-optimization, planning reserve margins, capacity procurement, resource accreditation, and reliability/market-design trade-offs.
- Added a worked numerical solution for merit-order dispatch, reserve shortfall scenarios, capacity procurement arithmetic, and the co-optimization LP, including primal and dual interpretation checks.
- Added primary-source guidance requiring delivery-year-specific PJM manuals, auction results, and FERC-approved rules rather than stale market parameters.

## 2026-11-20 — Distribution engineering and Pennsylvania research expansion

- Added a radial distribution feeder DER hosting-capacity screening lab with synthetic inputs, first-order voltage calculations, branch thermal screening, reverse-flow flags, scenario sweeps, and regression tests.
- Added a reproducible IEEE 13-node OpenDSS benchmark runner using DSS-Python, with baseline and PV cases, node-level voltage exports, loss summaries, and a dedicated GitHub Actions workflow. The IEEE benchmark is explicitly distinguished from validation of the synthetic feeder.
- Added node-aligned scenario comparison, regression tests, and a verified baseline/500 kW result table. The baseline already exceeds a simple 1.05 pu maximum-voltage screen, so the coursework explicitly separates pre-existing operating conditions from incremental DER effects.
- Added a six-point PV penetration sweep (0–1,000 kW), baseline-aware voltage-screen interpretation, CSV exports, and CI execution.
- Added an applied IEEE 13-node benchmark assignment and solution guide to Y1-01, with voltage and load sensitivity experiments and explicit model-comparison requirements.
- Added an applied radial-feeder DER problem set and worked solution notes to Y1-01.
- Extended economic dispatch with carbon pricing and flexible-demand optimization, including cost/emissions decomposition and automated tests.
- Added a carbon-pricing and demand-response problem set with worked solution notes to Y1-02.
- Added a non-exporting behind-the-meter storage optimization lab with PV curtailment, grid-import no-export constraint, cyclic state of charge, throughput degradation cost, synthetic time-series inputs, and unit tests.
- Added a Y1-02 assignment and solution notes that connect the BTM storage model to the Pennsylvania interconnection policy casebook.
- Expanded continuous integration to test and smoke-run six computational projects.
- Added a Pennsylvania public-data feasibility memo separating what can be observed from what remains unavailable or requires docket-level retrieval.
- Updated the Pennsylvania DER casebook with the December 3, 2025 Commission-order milestone and the distinction between a proposed hosting-capacity increase and independently measured feeder headroom.
- Added analysis of Pennsylvania's proposed Chapter 57 DER aggregation rules, current IRRC status, and a Y1-03 problem set with worked solutions. The materials explicitly distinguish proposed wholesale aggregation rules from distribution interconnection requirements.
- Added current Pennsylvania hosting-capacity legislative context and refreshed PJM and utility tariff source verification.

## 2026-11-20 — Year 1 curriculum and research infrastructure expansion

- Added Problem Sets 1 and 2 with worked solution notes to all four Year 1 courses.
- Added a three-bus DC power-flow lab with a per-unit network model, slack-bus solution, branch-flow checks, and automated tests.
- Added a battery arbitrage optimization lab with intertemporal state-of-charge constraints, efficiency, and degradation-cost scenarios.
- Added a two-node congestion dispatch lab with nodal-price duals and automated tests.
- Added a reproducible OLS / HC3 inference lab with deterministic synthetic data, data dictionary, and tests.
- Expanded CI to test all computational labs and run smoke tests.
- Added a core reading list with publisher/journal verification.
- Added literature-review, research-protocol, and dataset-intake templates.
- Added a Pennsylvania distribution DER interconnection / PJM wholesale aggregation casebook based on public tariff, FERC, and PJM sources, including a versioned source register and institutional responsibility matrix.
- Added a Year 1 study plan and granular assessment tracker.
- Corrected arithmetic and model-formulation issues identified during review.
- Strict MkDocs build and GitHub Pages deployment both succeeded in GitHub Actions; published site URL: https://asm-21.github.io/energy-systems-doctoral-program/.
