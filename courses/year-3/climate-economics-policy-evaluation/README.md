# Y3-01: Climate Economics and Policy Evaluation

**Status:** Roadmap. This specification is written. [Problem Set 1](problem-set-01-externalities-scc.md) with [worked solutions](problem-set-01-externalities-scc-solutions.md) and its tested [companion lab](../../../projects/energy-economics/climate-damages-discounting/README.md) are published as a draft; Problem Sets 2 to 5 and the lab extensions are not written yet. Do not schedule the course until the Year 2 primary branch is under way.  
**Level:** Advanced graduate / doctoral preparation  
**Prerequisites:** [Y1-02 Energy Economics](../../year-1/y1-02-energy-economics/README.md) (externalities, merit order, carbon pricing in dispatch) and [Y2-02 Graduate Econometrics and Causal Inference](../../year-2/graduate-econometrics-causal-inference/README.md) (potential outcomes, difference-in-differences, synthetic control, pre-analysis plans). [Y1-04 Applied Quantitative Methods](../../year-1/y1-04-quantitative-methods/README.md) is assumed for data handling. **Diagnostic:** without notes, rework [Y1-02 Problem Set 3](../../year-1/y1-02-energy-economics/problem-set-03-carbon-demand-response.md), [Y2-02 Problem Set 3](../../year-2/graduate-econometrics-causal-inference/problem-set-03-panel-did-event-studies.md) and [Y2-02 Problem Set 5](../../year-2/graduate-econometrics-causal-inference/problem-set-05-synthetic-control.md). **Remediation:** if any of the three cannot be completed, repeat that module and its lab before starting; if only the econometrics is weak, take Y2-02 first.  
**Planned effort:** **40 hours** (35–50 hour planning range); about 10 weeks at 4 hours per week, 8–17 weeks across the program's 3–5 hour weekly budget. Study it as the single primary course for that period.  
**Position in sequence:** First Year 3 course. It turns the Year 1 externality and dispatch models and the Year 2 identification methods into policy evaluation. It supplies the emissions accounting used in [Y3-02](../grid-integration-storage-transmission-der/README.md) and the evidence standard applied to industrial-policy claims in [Y3-03](../energy-institutions-security-industrial-policy/README.md).

## Purpose and scope

The course asks one question: how much does a climate policy reduce emissions, at what cost, and for whom? Answering it needs three capabilities that earlier courses develop separately. The learner must state the welfare case for a policy and its limits, measure the emissions change the policy causes rather than the change that happened alongside it, and trace who bears the cost.

The course covers the externality case for carbon pricing and the social cost of carbon; prices versus quantities under uncertainty; standards, subsidies and clean-energy mandates as second-best instruments; marginal versus average emissions factors and why the choice changes a program's measured effect; leakage, pass-through and incidence; and ex post evaluation of an actual program with a credible counterfactual.

**Notation and units.** Emissions in metric tons of CO2 (tCO2) or short tons where a source reports them, stated each time; emissions rates in tCO2/MWh; prices in USD/tCO2 and USD/MWh with the dollar year stated; discount rates as annual real rates. An average emissions factor is total emissions divided by total generation over a period; a marginal emissions factor is the change in emissions per MWh change in load or net load, which must be estimated or modeled.

**Excluded.** The course does not build an integrated assessment model, estimate damage functions, or treat climate science; it takes damages as inputs and examines their sensitivity. It does not cover international climate negotiations, non-electricity sectors beyond what a chosen program needs, or the legal status of any rule beyond recording it. Grid integration of the resources that policies favor is left to Y3-02, and the political economy of subsidies and supply chains to Y3-03. Methods already taught in Y2-02 (estimators, inference, placebo logic) are applied here, not re-taught.

## Learning outcomes

By the end, the learner should be able to:

1. Derive the Pigouvian tax for a stock or flow externality and explain why a social cost of carbon estimate depends on the damage function, discount rate and time horizon.
2. Derive the Weitzman prices-versus-quantities result for quadratic benefits and costs, and use relative slopes to recommend a tax, a cap or a hybrid with a price collar.
3. Compare carbon pricing with performance standards, output subsidies and clean-energy mandates on cost-effectiveness, incidence and the information each requires.
4. Compute average and marginal emissions factors for a dispatch model and show, with a worked case, how the choice changes the measured emissions benefit of a load-shifting, efficiency or renewable program.
5. Estimate carbon cost pass-through in a clearing model and decompose incidence among consumers, generators and government revenue.
6. Explain emissions leakage in a partially covered market and evaluate a border adjustment or output-based allocation as a response.
7. Write a pre-analysis plan for an ex post evaluation that fixes the estimand, treatment definition, comparison group, outcome, inference method and falsification tests before outcomes are examined.
8. Implement a synthetic control or difference-in-differences evaluation of a public program on public data, with placebo tests and at least two robustness checks.
9. Assess distributional effects across income groups, regions or pollution-exposed communities, and distinguish local co-pollutant effects from CO2 effects.
10. Communicate a policy finding in a memo that separates the estimated effect, its uncertainty, the welfare interpretation and the limits of external validity.

## Learning sequence

| Stage | Topic | Required activity | Evidence |
|---|---|---|---|
| 1 | Externalities and the social cost of carbon | Nordhaus (2019); EPA (2023) executive summary and its current federal status | PS1 |
| 2 | Instrument choice under uncertainty | Weitzman (1974); Goulder and Parry (2008) | PS2 |
| 3 | Marginal versus average emissions | Callaway, Fowlie and McCormick (2018); Cullen (2013); dispatch lab extension | PS3, LAB1 |
| 4 | Pass-through, incidence and leakage | Fowlie, Reguant and Ryan (2016); market-design sequence step 1 | PS4 |
| 5 | Distribution and co-pollutants | Fowlie, Holland and Mansur (2012) | PS4, MEMO |
| 6 | Ex post evaluation design | Andersson (2019) as a model; pre-analysis plan | PS5, LAB2 |
| 7 | Synthesis | Final evaluation and memo | COURSE, SYN |

Stages 1–2 are the welfare foundations; stages 3–5 are measurement and incidence; stage 6 applies Y2-02 identification to an actual program; stage 7 integrates. Stage 3 depends on the Y1-02 merit-order lab and stage 6 on Y2-02 Problem Sets 3 and 5. The rows are stages, not calendar weeks.

## Core materials

All items below were verified 2026-12-25 against the publisher, journal or issuing agency page. Journal articles may require purchase or institutional access; agency documents are free.

**Required**

- Nordhaus, William. "Climate Change: The Ultimate Challenge for Economics." *American Economic Review* 109(6), 1991–2014 (2019). [AEA](https://www.aeaweb.org/doi/10.1257/aer.109.6.1991). DOI 10.1257/aer.109.6.1991.
- Weitzman, Martin L. "Prices vs. Quantities." *Review of Economic Studies* 41(4), 477–491 (1974). [Oxford Academic](https://academic.oup.com/restud/article-abstract/41/4/477/1543334). DOI 10.2307/2296698.
- Goulder, Lawrence H., and Ian W. H. Parry. "Instrument Choice in Environmental Policy." *Review of Environmental Economics and Policy* 2(2), 152–174 (2008). [Oxford Academic](https://academic.oup.com/reep/article/2/2/152/1570798). DOI 10.1093/reep/ren005.
- Callaway, Duncan S., Meredith Fowlie, and Gavin McCormick. "Location, Location, Location: The Variable Value of Renewable Energy and Demand-Side Efficiency Resources." *Journal of the Association of Environmental and Resource Economists* 5(1), 39–75 (2018). [University of Chicago Press](https://www.journals.uchicago.edu/doi/abs/10.1086/694179). DOI 10.1086/694179.
- Fowlie, Meredith, Stephen P. Holland, and Erin T. Mansur. "What Do Emissions Markets Deliver and to Whom? Evidence from Southern California's NOx Trading Program." *American Economic Review* 102(2), 965–993 (2012). [AEA](http://www.aeaweb.org/articles.php?doi=10.1257/aer.102.2.965). DOI 10.1257/aer.102.2.965.
- Andersson, Julius J. "Carbon Taxes and CO2 Emissions: Sweden as a Case Study." *American Economic Journal: Economic Policy* 11(4), 1–30 (2019). [AEA](https://www.aeaweb.org/doi/10.1257/pol.20170144). DOI 10.1257/pol.20170144.

**Required primary source (time-sensitive)**

- U.S. Environmental Protection Agency. *Report on the Social Cost of Greenhouse Gases: Estimates Incorporating Recent Scientific Advances*. National Center for Environmental Economics and Climate Change Division, November 2023. Docket EPA-HQ-OAR-2021-0317. [EPA PDF](https://www.epa.gov/system/files/documents/2023-12/epa_scghg_2023_report_final.pdf). Accessed 2026-12-25. Read it as a methods document. Its estimates no longer set federal practice: Executive Order 14154 disbanded the Interagency Working Group on the Social Cost of Greenhouse Gases and withdrew its guidance, and Office of Management and Budget memorandum [M-25-27](https://www.whitehouse.gov/wp-content/uploads/2025/02/M-25-27-Guidance-Implementing-Section-6-of-Executive-Order-14154-Entitled-Unleashing-American-Energy.pdf) (May 5, 2025; accessed 2026-12-25) states that a uniform federal estimate is no longer policy, that cases requiring monetization should be few or none, and that any required monetization should follow OMB Circular A-4 (2003). Before citing either document, check whether a later memorandum, rule or court decision has changed that status and record what you found.

**Recommended**

- Cullen, Joseph. "Measuring the Environmental Benefits of Wind-Generated Electricity." *American Economic Journal: Economic Policy* 5(4), 107–133 (2013). [AEA](https://www.aeaweb.org/articles?id=10.1257%2Fpol.5.4.107). DOI 10.1257/pol.5.4.107.
- Fowlie, Meredith, Mar Reguant, and Stephen P. Ryan. "Market-Based Emissions Regulation and Industry Dynamics." *Journal of Political Economy* 124(1), 249–302 (2016). [University of Chicago Press issue page](https://www.journals.uchicago.edu/toc/jpe/2016/124/1). DOI 10.1086/684484.

**Public data for the empirical work**

- U.S. EPA, [Clean Air Markets Program Data (CAMPD)](https://campd.epa.gov/): unit-level hourly emissions and generation for covered power plants.
- U.S. EIA, [electricity data](https://www.eia.gov/electricity/data.php), in particular [Form EIA-923](https://www.eia.gov/electricity/data/eia923/) plant-level generation and fuel consumption: state and plant generation, fuel and emissions series.

Record the download date, query parameters, file hash and data vintage for every extract. Do not commit large raw extracts; commit the acquisition script and a data dictionary.

## Planned problem sets

PS1 is published; PS2 to PS5 are not written yet. Each follows the Y2-04 pattern: analytical problems, a computational problem using an existing lab, a primary-source problem, and worked solutions whose numbers come from code that was run.

**PS1. Externalities, damages and the social cost of carbon.** Derive the first-best Pigouvian tax for a flow pollutant and for a stock pollutant with a constant decay rate. Use a stated damage path to compute the present value of one ton emitted today under constant discount rates and under a Ramsey rule, and show how much of the estimate comes from damages more than 100 years out. Compare the structure of the EPA (2023) estimate with Nordhaus (2019), and write a short note on what the 2025 change in federal practice (Executive Order 14154 and M-25-27) does and does not change about the economics.

**PS2. Prices versus quantities.** Derive the Weitzman expected-welfare comparison for linear marginal benefit and cost curves with an additive cost shock. Apply it to a stated electricity-sector abatement curve, then add a price collar to a cap and show how the floor and ceiling change expected welfare and price volatility. Discuss banking and the stock nature of CO2 as reasons the flow-pollutant result may not carry over, using Goulder and Parry (2008).

**PS3. Marginal versus average emissions factors.** Using the merit-order dispatch lab on a synthetic fleet, compute hourly average and marginal emissions factors across a load range and a carbon-price range. Evaluate a synthetic load-shifting program and a solar addition under both factors, and identify the hours where the two give opposite signs for the program's benefit. Read Callaway, Fowlie and McCormick (2018) and explain which of their empirical choices the teaching model cannot reproduce.

**PS4. Pass-through, incidence, leakage and co-pollutants.** Use step 1 of the market-design sequence to estimate carbon cost pass-through to the clearing price and split the change in surplus among load, generators and carbon revenue. Add an uncovered neighboring zone with a transfer limit to show leakage, then test output-based allocation as a response. Close with a distributional problem built on Fowlie, Holland and Mansur (2012): what a hot-spot test needs, and why a CO2 policy's incidence differs from its local pollution incidence.

**PS5. Ex post evaluation with a credible counterfactual.** Write a pre-analysis plan for the evaluation of one public program (for example a state or regional carbon price, an emissions trading program, or a clean-energy standard) using public EIA or CAMPD data. Implement the planned synthetic control or difference-in-differences estimator, run in-space and in-time placebos, and report the effect with its uncertainty. Use Andersson (2019) as the model of structure, not as an answer key, and state every departure from the plan.

## Required assessments

| ID | Assignment | Planned hours | Assignment link | Solution / status |
|---|---|---:|---|---|
| PS1 | Externalities, damages and the social cost of carbon | 4 | [Problem Set 1](problem-set-01-externalities-scc.md) | [Worked solutions](problem-set-01-externalities-scc-solutions.md) (Problems 1 to 4; Problem 5 has no key); [lab](../../../projects/energy-economics/climate-damages-discounting/README.md) tests pass |
| PS2 | Prices versus quantities | 4 | Not yet published | Not yet published |
| PS3 | Marginal versus average emissions factors | 4 | Not yet published | Not yet published |
| PS4 | Pass-through, incidence, leakage and co-pollutants | 4 | Not yet published | Not yet published |
| PS5 | Ex post evaluation with a credible counterfactual | 5 | Not yet published | Not yet published |
| LAB1 | Emissions-factor extension of the [merit-order dispatch lab](../../../projects/energy-economics/merit-order-dispatch/README.md) and [market-design sequence](../../../projects/energy-economics/market-design-sequence/README.md) | 3 | Extension not yet written | Existing lab tests pass; extension tests not yet written |
| LAB2 | Program evaluation with the [synthetic control](../../../projects/econometrics/synthetic-control/README.md) and [difference-in-differences](../../../projects/econometrics/difference-in-differences/README.md) labs on public data | 3 | Extension not yet written | Existing lab tests pass; public-data workflow not yet written |
| MEMO | Distributional policy memo (1,000–1,500 words) | 3 | Specified below | Rubric below |
| SYN | Concept map and self-assessment | 2 | Specified below | Self-assessed against the [program rubric](../../../ACADEMIC_STANDARDS.md) |
| COURSE | Ex post evaluation paper | 8 | Specified below | Rubric below |

Total planned effort: **40 hours** (4 + 4 + 4 + 4 + 5 + 3 + 3 + 3 + 2 + 8). This is a planning estimate built from the assessments above. It is not yet in [progress/course-tracker.csv](../../../progress/course-tracker.csv), which currently lists Year 1 only; add the row when the course moves from Roadmap to Planned, and recalibrate after the first learner pass.

**Course weights (internal self-assessment, not grades):** problem sets 35%; labs 15%; memo 10%; final paper 35%; concept map and self-assessment 5%.

**Outcome coverage:** outcome 1 in PS1; 2 in PS2; 3 in PS2 and PS4; 4 in PS3 and LAB1; 5 and 6 in PS4; 7 and 8 in PS5, LAB2 and COURSE; 9 in PS4, MEMO and COURSE; 10 in MEMO and COURSE.

## Computational and empirical work

**PS1 companion: climate damages and discounting (synthetic).** A standard-library [lab](../../../projects/energy-economics/climate-damages-discounting/README.md) computes the Pigouvian tax for a flow pollutant, the exact present value of a ton added to a decaying stock, and the present value of one ton of CO2 under a stated multi-box decay path with constant, Ramsey and uncertain discount rates. Tests check every closed form against a year-by-year sum and the figures quoted in the solutions. Its inputs are synthetic and its outputs are not an estimate of the social cost of carbon.

**LAB1: emissions factors (synthetic).** Reuses the [merit-order dispatch lab](../../../projects/energy-economics/merit-order-dispatch/README.md) (single-node LP with a carbon price; NumPy and SciPy) and step 1 of the [market-design sequence](../../../projects/energy-economics/market-design-sequence/README.md) (carbon pass-through). The extension adds a load sweep and reports average and marginal emissions factors in tCO2/MWh. Planned tests: the marginal factor equals the emissions rate of the marginal unit away from switching points; average and marginal factors coincide for a single-unit fleet; emissions are non-increasing in the carbon price for a fixed load. Data are synthetic. A single-node, single-hour model has no transmission, commitment, imports or ramping, which are the reasons empirical marginal factors differ from modeled ones.

**LAB2: program evaluation (observational public data).** Reuses the [synthetic control](../../../projects/econometrics/synthetic-control/README.md) and [difference-in-differences](../../../projects/econometrics/difference-in-differences/README.md) labs (both tested on synthetic data with known effects). The extension adds a scripted acquisition step for EIA or CAMPD data, a data audit (missing units, retirements, reporting changes), and a known-truth check: inject a synthetic effect into the real pre-period and confirm the estimator recovers it. Outputs built on synthetic inputs must carry a synthetic-data banner. A passing test suite shows the code computes what it claims; it does not show that the comparison group is valid.

Optional reuse: the [interrupted time series lab](../../../projects/econometrics/interrupted-time-series/README.md) for single-unit designs, and the [EIA state residential panel](../../../projects/econometrics/eia-state-residential-panel/README.md) for its acquisition and audit pattern.

## Final project and assessment

**Question.** Did one named public climate or air-quality program reduce power-sector emissions, by how much relative to a stated counterfactual, and who bore the cost? The learner picks the program, the jurisdiction and the outcome (CO2, or a co-pollutant with its own exposure analysis).

**Minimum deliverables.**

1. The pre-analysis plan from PS5, dated before outcome data were examined, and a log of every departure.
2. A 3,000–4,500 word paper: institutional background with the program's rule text identified by version, effective date and access date; design; data; results; robustness; emissions-accounting check (average versus marginal framing of any avoided-emissions claim); distributional analysis; limitations.
3. The MEMO: a 1,000–1,500 word policy memo for a non-technical reader stating the estimated effect, its uncertainty, who gains and who pays, and what the evidence cannot establish.
4. A reproducibility package: acquisition script, data dictionary, analysis code with tests, and every figure and table regenerated from code.

**Limits on claims.** A causal claim needs the identifying assumption stated and tested as far as the data allow. A synthetic control placebo rank is a descriptive diagnostic, not a design-based p-value. A welfare statement needs a stated damage value and its source; give results at more than one value.

**Rubric weights (self-assessment).**

| Criterion | Weight | Meets the standard when |
|---|---:|---|
| Question and estimand | 10% | One program, one outcome, one estimand, stated before analysis |
| Identification and plan | 20% | Assumptions explicit; plan dated; departures logged and justified |
| Emissions accounting | 15% | Units, factor type and data vintage stated; average versus marginal issue addressed |
| Implementation and reproducibility | 15% | Clean-clone rerun reproduces every number; tests pass |
| Robustness | 15% | Placebos plus at least two robustness checks, reported whether or not they agree |
| Distribution and incidence | 15% | Who pays and who gains, with the relevant geography or income grouping |
| Communication and limits | 10% | Memo is decision-useful; limits and external validity stated |

The work must also meet the [program rubric](../../../ACADEMIC_STANDARDS.md): at least 18/24 with no zero in technical rigor, evidence or reproducibility.

## Completion gate

The course is complete only when all of the following exist as the learner's own work:

- PS1–PS5 attempted before their solutions were consulted, then corrected, with corrections kept;
- LAB1 and LAB2 extensions run from a clean clone with tests passing, and at least one LAB1 result varied and explained;
- the dated pre-analysis plan, final paper, memo and reproducibility package;
- a concept map linking externality theory, instrument choice, emissions accounting and evaluation design;
- a self-assessment against the program rubric naming the weakest outcome and the evidence for that judgment;
- actual hours and evidence links recorded in [progress/course-tracker.csv](../../../progress/course-tracker.csv) once the course row exists.

Reading the materials or the solutions does not count as completion.

## Next step

Proceed to [Y3-02 Grid integration: storage, transmission, demand response and DER aggregation](../grid-integration-storage-transmission-der/README.md). It uses this course's marginal emissions accounting when valuing storage and flexible demand, and its evaluation discipline when judging demand response baselines. Before advancing, the learner should be able to explain, from their own PS3 and final paper, why a program's avoided-emissions estimate can change sign with the emissions factor used. Return to the [Year 3 guide](../README.md) for the full sequence.
