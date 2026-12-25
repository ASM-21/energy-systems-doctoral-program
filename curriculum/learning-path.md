# Learning Path

This is the program in order: what to study, what each stage needs first, how long it takes at the program's pace, and how to tell that a stage is finished. The [curriculum map](course-map.md) holds the full dependency detail; this page is the route through it.

!!! note "How to read the hours"
    Year 1 hours are the planning baselines in the [Year 1 study plan](../progress/year-1-study-plan.md). Year 2 hours are the course guides' planning ranges, which are still preliminary. Week counts assume **4 hours per week**, the middle of the 3–5 hour budget. They are planning estimates, not deadlines, and they will be recalibrated from actual hours recorded in the [progress tracker](../progress/README.md).

## The route at a glance

```mermaid
flowchart LR
    O["Stage 0<br/>Orientation<br/>~8 h"] --> A["Y1-01<br/>Power systems<br/>42 h"]
    A --> B["Y1-02<br/>Energy economics<br/>35 h"]
    B --> C["Y1-04<br/>Quantitative methods<br/>40 h"]
    B --> D["Y1-03<br/>Markets, regulation, PJM<br/>51 h"]
    C --> D
    D --> G1{{"Year 1 gate<br/>integration project<br/>25 h"}}
    G1 --> M["Y2-01<br/>Advanced mathematics<br/>60–75 h"]
    M --> E["Y2-02<br/>Econometrics and<br/>causal inference<br/>60–75 h"]
    M --> F["Y2-04<br/>Market design and<br/>optimization<br/>45–60 h"]
    E -.-> I["Y2-03<br/>Infrastructure economics<br/>30–40 h"]
    F -.-> I
    E --> G2{{"Year 2 gate<br/>research synthesis<br/>25–40 h"}}
    F --> G2
    I -.-> G2
    G2 --> Y3["Year 3<br/>Policy, transition,<br/>strategic systems"]
    Y3 --> Y4["Year 4+<br/>Specialization and<br/>original research"]
```

Solid arrows are the main sequence. Dashed arrows are taken when the research question needs them. In Year 2, choose **one** of Y2-02 or Y2-04 as the primary methods branch.

| Stage | What it builds | Hours | Weeks at 4 h/week | Cumulative weeks | Status |
|---|---|---:|---:|---:|---|
| 0. Orientation | Diagnostic, environment, study plan | ~8 | 2 | 2 | Active |
| 1a. [Y1-01 Power systems](../courses/year-1/y1-01-power-systems/README.md) | Grid physics, power flow, feeder constraints | 42 | 10–11 | 13 | Active |
| 1b. [Y1-02 Energy economics](../courses/year-1/y1-02-energy-economics/README.md) | Dispatch, welfare, externalities, storage economics | 35 | 9 | 22 | Active |
| 1c. [Y1-04 Quantitative methods](../courses/year-1/y1-04-quantitative-methods/README.md) | Public data, audits, OLS, description versus causation | 40 | 10 | 32 | Active |
| 1d. [Y1-03 Markets, regulation, PJM](../courses/year-1/y1-03-markets-regulation-pjm/README.md) | Institutions, wholesale markets, rate design, interconnection | 51 | 13 | 45 | Active |
| 1e. [Year 1 integration project](../courses/year-1/README.md) | One question answered end to end with public evidence | 25 | 6 | 51 | Active |
| 2a. [Y2-01 Advanced mathematics](../courses/year-2/advanced-mathematics-energy-systems/README.md) | Proof, optimization, duality, stochastic and network methods | 60–75 | 15–19 | 66–70 | Planned |
| 2b. Primary branch: [Y2-02 Econometrics](../courses/year-2/graduate-econometrics-causal-inference/README.md) **or** [Y2-04 Market design](../courses/year-2/electricity-market-design-optimization/README.md) | Identification **or** OPF, reserves, commitment, market power | 45–75 | 11–19 | 77–89 | Planned |
| 2c. [Y2-03 Infrastructure economics](../courses/year-2/infrastructure-economics-utility-investment/README.md) (if needed) | Revenue requirements, cost allocation, rate design, investment timing | 30–40 | 8–10 | 85–99 | Planned |
| 2d. Year 2 research synthesis | Reproducible paper with sensitivity analysis | 25–40 | 6–10 | 91–109 | Planned |
| 3. [Year 3 policy and strategic systems](../courses/year-3/README.md) | Climate policy, grid integration, institutions, energy security | To be set | To be set | — | Roadmap |
| 4+. Specialization | Original research in one concentration | Open-ended | — | — | Open-ended |

Year 1 totals about 201 hours including orientation, or roughly one calendar year at 4 hours per week. Year 2, with one primary branch, Y2-03 and a synthesis, is roughly another 160–230 hours. Y1-04 can overlap with Y1-01 and Y1-02 once the data setup is comfortable; when it does, the calendar shortens but the weekly total stays at 3–5 hours.

## Stage by stage

Each stage lists what it needs first, what to do, and an **exit check**. The exit check is a short self-test: if any item cannot be done from memory or from your own work products, the stage is not finished. The formal completion gate in each course guide still governs; the exit check is the quick version.

### Stage 0. Orientation (about 2 weeks)

**Needs first:** nothing.

**Do:**

1. Read the [program overview](program-overview.md) and [how to use the program](learning-guide.md).
2. Take the [prerequisite diagnostic](prerequisites.md) and note the specific gaps it finds.
3. Set up Python and Git with the [software setup guide](../resources/software-setup.md), then run `make test` and `make docs` once from a clean clone.
4. Write a first [research log](../progress/research-log.md) entry: baseline knowledge, open questions, and a weekly study window you can actually keep.

**Exit check:**

- [ ] Every lab's tests pass on your machine from a clean environment.
- [ ] You have a written list of prerequisite gaps and a targeted fix for each, not a plan to redo whole undergraduate courses.
- [ ] You have a fixed weekly window and a place to record actual hours.

### Stage 1a. Y1-01 Power systems (weeks 3–13)

**Needs first:** calculus, linear algebra, introductory ODEs, basic circuits, probability, programming.

**Do:** Problem Sets 1–5 in order; labs LAB1–LAB4: [three-bus DC power flow](../projects/power-systems/three-bus-dc-power-flow/README.md), [radial DER hosting capacity](../projects/power-systems/radial-der-hosting-capacity/README.md), the [IEEE 13-node OpenDSS benchmark](../projects/power-systems/radial-der-hosting-capacity/benchmarks/ieee13-opendss/README.md) and [flexible interconnection](../projects/power-systems/flexible-interconnection/README.md); the technical report. The [AC power flow](../projects/power-systems/ac-power-flow-newton/README.md) and [DER interconnection screens](../projects/power-systems/der-interconnection-screens/README.md) labs are optional extensions outside the 42 hours.

**Exit check:**

- [ ] Convert a three-phase feeder quantity to per unit and back, with consistent bases, without notes.
- [ ] Write nodal balance for a three-bus network and explain what the DC approximation drops.
- [ ] Say which constraint, voltage or thermal, binds first on a short versus long feeder, and why.
- [ ] Explain in two sentences why a screening model is not an interconnection study.

### Stage 1b. Y1-02 Energy economics (weeks 14–22)

**Needs first:** intermediate microeconomics, calculus, basic statistics. Y1-01 recommended.

**Do:** Problem Sets 1–4; the [merit-order dispatch](../projects/energy-economics/merit-order-dispatch/README.md), [battery arbitrage](../projects/energy-economics/storage-arbitrage/README.md) and [non-exporting BTM storage](../projects/energy-economics/non-exporting-btm-storage/README.md) labs; the final analysis. The [market-design sequence](../projects/energy-economics/market-design-sequence/README.md) is an optional extension.

**Exit check:**

- [ ] Clear a merit-order market by hand, name the marginal unit, and compute the surplus change from a policy shock.
- [ ] Explain why short-run marginal cost, average cost and levelized cost give different answers to the same question.
- [ ] Compare a carbon price and a performance standard on cost, emissions and who pays.
- [ ] Set up a storage dispatch problem with its intertemporal constraint and say what a price-taker assumption hides.

### Stage 1c. Y1-04 Quantitative methods (weeks 23–32, may overlap)

**Needs first:** probability and statistics, linear algebra, Python or R, basic Git.

**Do:** Problem Sets 1–3; the [OLS and robust inference](../projects/econometrics/ols-energy-demand/README.md) lab and the [EIA state residential panel](../projects/econometrics/eia-state-residential-panel/README.md) lab; the final reproducible analysis.

**Exit check:**

- [ ] Take a raw public file to an audited analysis table with a data dictionary and a rerun script.
- [ ] State the estimand before choosing the estimator, and say whether the result is descriptive, predictive or causal.
- [ ] Explain an omitted-variable bias in your own analysis and the direction it pushes the estimate.
- [ ] Report a coefficient with an uncertainty interval and say what clustering assumption it rests on.

### Stage 1d. Y1-03 Markets, regulation, and PJM (weeks 33–45)

**Needs first:** Y1-01 and Y1-02, or equivalent. Y1-04 before or alongside.

**Do:** Problem Sets 1–6; the [two-node congestion](../projects/power-systems/two-node-congestion/README.md) and [energy and reserve co-optimization](../projects/energy-economics/energy-reserve-cooptimization/README.md) labs and the source exercise; the final report and brief.

**Exit check:**

- [ ] Place FERC, the state commission, the RTO, NERC, the utility and the market monitor on one diagram and say who decides what.
- [ ] Distinguish energy, capacity, ancillary services and transmission rights, with one actual rule cited by version and date.
- [ ] Explain a revenue requirement and a rate design without conflating cost recovery with efficient pricing.
- [ ] Read a primary document and say whether it is an order, a settlement, testimony or a tariff, and what that status means.

### Stage 1e. Year 1 integration project (weeks 46–51)

**Needs first:** all four Year 1 courses at their completion gates.

**Do:** the integration project in the [Year 1 guide](../courses/year-1/README.md): a narrow question, an institutional and literature review, a transparent dataset or model, an analysis, a brief, and a reproducibility package.

**Year 1 gate (move to Year 2 only when all hold):**

- [ ] Represent a simplified power system and defend its network assumptions.
- [ ] Explain dispatch, marginal cost, welfare and the key features of electricity markets.
- [ ] Separate the roles of FERC, state commissions, utilities and PJM using primary sources.
- [ ] Acquire and audit public data, produce reproducible analysis, and state its uncertainty.
- [ ] Define a narrow research question and say what evidence would and would not identify its answer.
- [ ] All four course rows in the [course tracker](../progress/course-tracker.csv) show actual hours and evidence links.

### Stage 2a. Y2-01 Advanced mathematics

**Needs first:** the Year 1 gate; the prerequisite diagnostic rerun at Year 2 level.

**Do:** Problem Sets 1–9 (Problem Set 10 on queueing is optional). Defer advanced modules not needed by your chosen branch.

**Exit check:**

- [ ] Derive the KKT conditions for a dispatch problem and interpret every multiplier.
- [ ] Prove or disprove convexity of a stated problem and say what fails without it.
- [ ] Simulate a stochastic process and check the result against its analytical moments.

### Stage 2b. Primary branch: Y2-02 or Y2-04

Pick by research question. Choose **Y2-02** for policy evaluation, interconnection outcomes, program impacts or utility investment effects. Choose **Y2-04** for dispatch, congestion, reserves, resource adequacy and transmission.

**Y2-02 exit check:**

- [ ] Write a pre-analysis plan with an estimand, an assignment mechanism and a falsification test before touching outcome data.
- [ ] Defend a difference-in-differences or synthetic-control design against the strongest threat to it.
- [ ] Explain when staggered adoption breaks two-way fixed effects and what to use instead.
- [ ] Estimate cumulative incidence with competing exits and censoring, explain why one minus Kaplan-Meier overstates it, and say which question a cause-specific and a Fine-Gray hazard ratio each answer.

**Y2-04 exit check:**

- [ ] Formulate a three-bus DC-OPF, solve it, and check every LMP against a finite difference.
- [ ] Co-optimize energy and reserves and explain the reserve price as an opportunity cost.
- [ ] Explain why unit commitment needs uplift and what a pricing rule does about it.
- [ ] Show that a non-pivotal supplier can still profit from withholding, and say what a pivotal-supplier test does and does not detect.
- [ ] Compute LOLE and EUE from a capacity outage table, and explain why a one-day-in-ten-years standard implies a value of lost load far above survey estimates.
- [ ] Explain why a lumpy unit and the fifth solar tranche accredit below their UCAP or nameplate share, and what a sloped capacity demand curve does to price in a shortfall.
- [ ] Split a transmission upgrade's benefit into production cost savings and transfers between load, generators and congestion rent, and show why the zone that pays may still lose.
- [ ] Check a DC-OPF dispatch in AC, report losses, MVA loading and reactive output, and say which decisions should not rest on the DC result alone.

### Stage 2c. Y2-03 Infrastructure economics (if the question needs it)

**Needs first:** Y1-02 and Y1-03; introductory corporate finance.

**Exit check:**

- [ ] Build a revenue requirement from rate base, cost of capital and depreciation, and reconcile it to class revenues.
- [ ] Show who bears a cost overrun under cost-of-service, formula rates and a performance-based plan.
- [ ] Show how much class revenue moves between coincident-peak, non-coincident and average-and-excess allocators and between minimum-system and zero-intercept classification, and why a revenue-neutral fixed-charge increase raises most customers' bills when usage is right-skewed.
- [ ] Value the option to defer a lumpy upgrade, separate it from the value of timing under certainty, and say what lead time or a planning criterion would change the trigger.
- [ ] Write a source-traceable memo on a public docket that passes the [final synthesis rubric](../courses/year-2/infrastructure-economics-utility-investment/final-synthesis-specification.md#rubric).

### Stage 2d. Year 2 research synthesis

**Year 2 gate:**

- [ ] A reproducible paper or technical study with formulation, data or model register, sensitivity analysis and a limitations section.
- [ ] A research presentation that a reader outside the program could follow.
- [ ] A focused literature review and data-feasibility assessment for the Year 3 or 4 question.

### Stage 3 and beyond

[Year 3](../courses/year-3/README.md) moves from methods to policy and strategic systems. Its courses are scoped but not yet built, and should not be scheduled until Year 2 is under way. Year 4 is specialization and original research; see [specialization pathways](course-map.md#specialization-pathways).

## Applied companion projects

These are separate public repositories by the same author. They are independent research projects, not course materials: they are not required, not assessed by this program, and not reviewed as part of it. They are listed because each one exercises methods taught at a specific stage, so they make useful worked examples once that stage is done.

| After stage | Repository | What it exercises |
|---|---|---|
| 1a Power systems | [saturationpoint](https://github.com/ASM-21/saturationpoint) | Feeder hosting limits under new electrified load |
| 1a Power systems | [screenblind](https://github.com/ASM-21/screenblind) | What simple interconnection, carbon and net-metering rules miss |
| 1b Energy economics | [phantomload](https://github.com/ASM-21/phantomload) | Demand response economics on EIA-861 filings |
| 1c Quantitative methods | [blinkrate](https://github.com/ASM-21/blinkrate) | How a measurement rule shapes reported reliability (EIA-861) |
| 1d Markets and regulation | [queuetax](https://github.com/ASM-21/queuetax) | Interconnection queue withdrawals and network-upgrade cost allocation |
| 1d Markets and regulation | [gatingfactor](https://github.com/ASM-21/gatingfactor) | Queues, hosting screens, rate design and carbon signals as limits on DER value |
| 2a Mathematics | [plumbcert](https://github.com/ASM-21/plumbcert) | Machine-checked certificates for engineering screening results |
| 2c Infrastructure economics | [reopt-billcheck](https://github.com/ASM-21/reopt-billcheck) | Independent bill calculation on utility rate structures |
| 3 Climate and sustainability | [olca-contrib](https://github.com/ASM-21/olca-contrib) | Life-cycle assessment tooling |

## Where you are

The program does not record learner progress on this page. Current status lives in the [course tracker](../progress/course-tracker.csv), the [assessment tracker](../progress/year-1-assessment-tracker.csv) and the [academic transcript](../progress/academic-transcript.md). A stage is complete only when its course completion gate is met with linked evidence.
