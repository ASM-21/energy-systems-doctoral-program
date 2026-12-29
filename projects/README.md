# Research and Technical Projects

Projects are the main evidence of applied mastery. Each project should have a defined question, scope, inputs, methods, deliverables, reproducibility instructions, and limitations.

## Project standards

Use the [computational project template](project-template.md) for new or substantially revised project pages. The template is a quality checklist, not a requirement to force every project type into an identical report. Data pipelines and empirical studies must add provenance, schema, and identification details; engineering models must add equations, units, boundary conditions, and benchmark cases.
- Separate synthetic demonstrations from empirical results using real-world data.
- Document data licensing and provenance before downloading or committing data.
- Avoid confidential utility/employer/customer data.
- Include tests for data transformations and core calculations.
- Use versioned assumptions and explain scenario choices.
- Provide a short policy/decision summary alongside technical artifacts.

## Subject-area learning paths

- [Power systems](power-systems/README.md) — network models, DER screening, dynamics, and reliability.
- [Energy economics](energy-economics/README.md) — dispatch, storage, reserves, and capacity planning.
- [Econometrics](econometrics/README.md) — regression, experiments, causal inference, and survival analysis.
- [Policy and infrastructure](policy-analysis/README.md) — Pennsylvania interconnection evidence, queueing, and regulatory research.

## Initial flagship research projects
- [Pennsylvania distribution DER interconnection capstone](policy-analysis/pa-distribution-interconnection-capstone/README.md) — reproducible 11-EDC, three-year descriptive baseline, peer comparisons, and a defensible design for follow-on application-level evaluation.
- [Interconnection queueing and process capacity](policy-analysis/interconnection-queueing/README.md) — Erlang-C M/M/c analysis, Little's Law, staffing sensitivity, and fixed-seed discrete-event simulation. Synthetic teaching model only.

## Computational labs
- [Battery arbitrage optimization](energy-economics/storage-arbitrage/README.md) — intertemporal storage scheduling, efficiency, and degradation
- [Merit-order economic dispatch](energy-economics/merit-order-dispatch/README.md) — single-node least-cost dispatch and marginal price
- [Market-design sequence](energy-economics/market-design-sequence/README.md) - the dispatch LP extended one feature at a time: carbon pass-through, demand-response compensation, ORDC scarcity pricing and revenue adequacy, storage price effects, and two-zone congestion
- [Energy and operating-reserve co-optimization](energy-economics/energy-reserve-cooptimization/README.md) — joint energy/reserve LP, capacity coupling, dual prices, and finite-difference validation
- [Utility regulatory economics](energy-economics/utility-regulatory-economics/README.md) — cost allocation, tariff arithmetic, regulatory incentive comparisons, and capital budgeting under uncertainty
- [Unit commitment](energy-economics/unit-commitment/README.md) — binary commitment, startup costs, and nonconvex dispatch
- [Market power screens and Cournot benchmarks](energy-economics/market-power-screens/README.md): HHI, residual supply and pivotal tests, physical and economic withholding, cost-based mitigation, Lerner index, and forward contracts
- [Resource adequacy, accreditation, and capacity markets](energy-economics/resource-adequacy-capacity/README.md): exact capacity outage tables, LOLE/LOLH/EUE, the VOLL implied by a reliability standard, load-carrying ELCC for lumpy units and solar tranches, and a capacity auction on a sloped demand curve
- [Stochastic and robust capacity planning](energy-economics/stochastic-robust-capacity-planning/README.md) — two-stage recourse, expected-value benchmarking, EVPI/VSS, and min-max robust capacity
- [Climate damages and discounting](energy-economics/climate-damages-discounting/README.md): Pigouvian taxes for flow and stock pollutants, the present value of one ton of CO2 under a stated decay path, and constant, Ramsey and uncertain discount rates
- [Three-bus DC power flow](power-systems/three-bus-dc-power-flow/README.md) — per-unit network matrix, slack bus, angles, and branch flows
- [Three-bus DC optimal power flow](power-systems/three-bus-dc-opf/README.md) — network-constrained dispatch, nodal prices, line shadow values, and finite-difference checks
- [Two-node congestion and nodal prices](power-systems/two-node-congestion/README.md) — network-constrained dispatch and dual values
- [Radial feeder DER hosting-capacity screen](power-systems/radial-der-hosting-capacity/README.md) — first-order radial voltage-drop approximation, branch loading, reverse flow, and PV penetration sweep
- [AC power flow by Newton-Raphson](power-systems/ac-power-flow-newton/README.md) — full balanced AC power flow with Gauss-Seidel and DC cross-checks, then a matched re-solve of the radial screen's feeder that measures where the screen changes the hosting-capacity answer
- [DER interconnection screens](power-systems/der-interconnection-screens/README.md): fault-current contribution (inverter versus synchronous), rapid voltage change on loss of output, 15%-of-peak versus minimum-load reverse-power screens, and IEEE 1547 Category B volt-var solved inside the AC power flow
- [Flexible interconnection and dynamic export envelopes](power-systems/flexible-interconnection/README.md) — compare fixed, scheduled, and dynamic export limits with PV and behind-the-meter storage
- [Frequency response and state-space dynamics](power-systems/frequency-response-dynamics/README.md) — eigenvalue stability, governor response, RK4 simulation, and explicit-Euler numerical stability
- [Stochastic resource-adequacy screen](power-systems/stochastic-adequacy/README.md) — Markov weather regimes, repairable unit outages, Monte Carlo LOLE/EUE, and simulation uncertainty
- [Network-flow and resilience screen](power-systems/network-flow-resilience/README.md) — Edmonds-Karp maximum flow, minimum-cut certificates, and capacity-aware contingency screening
- [Transmission expansion benefits and cost allocation](power-systems/transmission-expansion-benefits/README.md): two-zone dispatch with a transfer limit, surplus decomposition by zone and party, scenario benefit-cost screening with an incremental test, and four cost allocation rules
- [AC feasibility of a DC-OPF dispatch](power-systems/ac-feasibility-of-dc-opf/README.md): Newton-Raphson AC power flow at the Problem Set 2 dispatch, losses, MVA loading, reactive output, marginal loss factors, and the redispatch that restores feasibility
- [IEEE 13-node OpenDSS benchmark](power-systems/radial-der-hosting-capacity/benchmarks/ieee13-opendss/README.md) — AC-capable, unbalanced three-phase benchmark with PV scenario comparisons
- [OLS and robust inference](econometrics/ols-energy-demand/README.md) — reproducible synthetic regression workflow
- [EIA state residential electricity panel](econometrics/eia-state-residential-panel/README.md): scripted EIA API v2 acquisition with a synthetic fallback, state-year data audit, year and two-way fixed-effects OLS with state-clustered inference, diagnostics, grouped cross-validation, and a known-truth check that separates association from elasticity
- [Competing-risks survival analysis](econometrics/competing-risks-survival/README.md) — Kaplan-Meier net risk, Aalen-Johansen cumulative incidence, censoring, and interconnection outcome design
- [Randomized experiments and power](econometrics/randomized-experiments/README.md) — complete randomization, ITT, Neyman standard errors, randomization inference, MDE, and cluster design effects
- [Difference-in-differences and staggered adoption](econometrics/difference-in-differences/README.md) — 2×2 DID, cohort-time ATT, never-treated controls, and heterogeneous treatment effects
- [Synthetic control](econometrics/synthetic-control/README.md) — simplex-constrained donor weights, pre-period-only fitting, treatment gaps, and in-space placebo diagnostics
- [Interrupted time series](econometrics/interrupted-time-series/README.md) — segmented regression, Newey–West HAC inference, autocorrelation diagnostics, placebo dates, and bandwidth sensitivity

The radial feeder lab is a synthetic screening model. It is not an AC power-flow, protection, or utility interconnection study.
