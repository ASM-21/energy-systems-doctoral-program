# Y2-04 — Electricity Market Design and Optimization

**Status:** Planned; the full assessment sequence is drafted: Problem Sets 1–8 with worked solutions, seven tested computational labs, and the final project specification with its version-specific PJM case. The course becomes active when the learner schedules it after Y2-01.  
**Level:** Advanced graduate / doctoral preparation  
**Prerequisites:** Y1-01 Power Systems, Y1-02 Energy Economics, and Y1-03 Markets/Regulation or equivalent; linear algebra, calculus, constrained optimization, and introductory probability. Complete the relevant modules of [Y2-01 Advanced Mathematical Methods](../advanced-mathematics-energy-systems/README.md) before beginning the optimization sequence.  
**Planned effort:** 45–60 hours over approximately 20–24 modular weeks, usually 2–3 hours per week within the total program budget.  
**Position in sequence:** Integrative technical/economic course linking network physics, optimization, wholesale market rules, and investment incentives.

## Purpose and scope

Study how electricity markets coordinate generation, transmission, reserves, and investment under physical network constraints. The course moves from economic dispatch and locational marginal pricing to optimal power flow, unit commitment, reserve procurement, market power, resource adequacy, and transmission expansion.

The objective is not to memorize PJM rules. It is to understand the economic and mathematical logic behind market mechanisms, identify where the assumptions of simplified models fail, and connect model results to actual tariffs, manuals, and regulatory authority.

This course will not reproduce the full PJM market software or substitute for operational training. All teaching models must identify omitted network, reliability, market, and settlement features.

## Learning outcomes

By the end, the learner should be able to:

1. Formulate economic dispatch as a constrained optimization problem and derive the relationship between marginal costs and prices.
2. Derive a DC optimal power-flow formulation from network balance and line-flow approximations.
3. Interpret locational marginal prices as dual values and explain the effects of congestion and losses.
4. Explain the differences between energy, operating reserves, capacity/resource adequacy, and ancillary-service products.
5. Formulate simplified reserve co-optimization and interpret energy and reserve shadow prices.
6. Explain unit commitment's mixed-integer structure, intertemporal constraints, and nonconvex costs.
7. Analyze market power, pivotal suppliers, offer behavior, and the role of market monitoring.
8. Compare capacity mechanisms and resource-adequacy approaches while identifying reliability and accreditation assumptions.
9. Evaluate transmission expansion and cost allocation using engineering benefits, market effects, and regulatory institutions.
10. Critique the external validity of simplified market models against actual RTO/ISO rules and data.

## Learning sequence

| Stage | Topic | Energy-system application | Evidence planned |
|---|---|---|---|
| 1 | Constrained dispatch and marginal pricing | Merit-order clearing and scarcity | PS1 published: analytical dispatch derivation and KKT/duality |
| 2 | Network-constrained dispatch | DC power flow, congestion, LMP | PS2 and tested three-bus DC-OPF lab published |
| 3 | AC OPF and model limits | Voltage, reactive power, losses, security | PS8 and tested AC feasibility lab published, ending in a model-risk memo |
| 4 | Operating reserves and co-optimization | Energy/reserve capacity coupling | PS3 and tested LP lab published |
| 5 | Unit commitment | Startup, minimum output, ramping, minimum up/down time | PS4 and tested two-period MILP published |
| 6 | Market power and monitoring | Pivotal supply, withholding incentives, mitigation | PS5 and tested market power lab published, including a market-monitor report exercise |
| 7 | Resource adequacy and capacity mechanisms | Accreditation, scarcity, capacity procurement | PS6 and tested resource adequacy lab published, including a PJM manual and design comparison |
| 8 | Transmission planning and cost allocation | Congestion, reliability, beneficiaries, regional planning | PS7 and tested transmission benefits lab published, including a public project case analysis |
| 9 | Synthesis | Compare market design alternatives | Final project specification published: research paper or technical memo with a version-specific PJM case |

## Required materials and references

- Stoft, Steven. *Power System Economics: Designing Markets for Electricity*. Wiley-IEEE Press, 2002.
- Kirschen, Daniel S., and Goran Strbac. *Fundamentals of Power System Economics*, 2nd ed. Wiley, 2018.
- Wood, Allen J., Bruce F. Wollenberg, and Gerald B. Sheblé. *Power Generation, Operation, and Control*. Wiley.
- Conejo, Antonio J., Miguel Carrión, and Juan M. Morales. *Decision Making Under Uncertainty in Electricity Markets*. Springer, 2010. Use selected chapters for stochastic market decisions.
- FERC, [Wholesale Electricity Markets: Overview and Guide](https://www.ferc.gov/wholesale-electricity-markets-overview-and-guide).
- PJM, [manuals and tariffs](https://www.pjm.com/library/manuals) and [Data Miner](https://dataminer2.pjm.com/).
- Monitoring Analytics, [PJM State of the Market reports](https://www.monitoringanalytics.com/reports/PJM_State_of_the_Market/).

The official RTO/ISO documents control claims about actual market rules. Textbooks explain general mechanisms; they do not establish the current PJM tariff or manual requirements. Record version, section, effective date, and access date.

## Existing computational foundations

These projects provide prerequisites and examples, but they do not yet constitute the complete Y2-04 assessment set:

- [Merit-order dispatch](../../../projects/energy-economics/merit-order-dispatch/README.md)
- [Two-node congestion and nodal prices](../../../projects/power-systems/two-node-congestion/README.md)
- [Three-bus DC power flow](../../../projects/power-systems/three-bus-dc-power-flow/README.md)
- [Energy and reserve co-optimization](../../../projects/energy-economics/energy-reserve-cooptimization/README.md)
- [Three-bus DC-OPF](../../../projects/power-systems/three-bus-dc-opf/README.md)
- [Stochastic and robust capacity planning](../../../projects/energy-economics/stochastic-robust-capacity-planning/README.md)
- [Market power screens and Cournot benchmarks](../../../projects/energy-economics/market-power-screens/README.md)
- [Stochastic resource-adequacy screen](../../../projects/power-systems/stochastic-adequacy/README.md)
- [Resource adequacy, accreditation, and capacity markets](../../../projects/energy-economics/resource-adequacy-capacity/README.md)
- [Transmission expansion benefits and cost allocation](../../../projects/power-systems/transmission-expansion-benefits/README.md)
- [AC feasibility of a DC-OPF dispatch](../../../projects/power-systems/ac-feasibility-of-dc-opf/README.md)

The models are intentionally simplified. Their READMEs state the assumptions and omissions. In particular, a single-period LP is not a unit-commitment model, and a DC network approximation is not an AC security-constrained dispatch model.

## Published assessment

- [Problem Set 1: Economic dispatch, Lagrangian duality, and marginal prices](problem-set-01-economic-dispatch-duality.md)
- [Problem Set 1 solution notes](problem-set-01-economic-dispatch-duality-solutions.md)
- [Problem Set 2: Three-bus DC optimal power flow and LMPs](problem-set-02-three-bus-dc-opf.md)
- [Problem Set 2 solution notes](problem-set-02-three-bus-dc-opf-solutions.md)
- [Problem Set 3: Energy and operating-reserve co-optimization](problem-set-03-energy-reserve-cooptimization.md)
- [Problem Set 3 solution notes](problem-set-03-energy-reserve-cooptimization-solutions.md)
- [Problem Set 4: Unit commitment, startup costs, and nonconvex dispatch](problem-set-04-unit-commitment.md)
- [Problem Set 4 solution notes](problem-set-04-unit-commitment-solutions.md)
- [Problem Set 5: Market power, pivotal suppliers, and mitigation](problem-set-05-market-power-monitoring.md)
- [Problem Set 5 solution notes](problem-set-05-market-power-monitoring-solutions.md)
- [Problem Set 6: Resource adequacy, accreditation, and capacity mechanisms](problem-set-06-resource-adequacy-capacity.md)
- [Problem Set 6 solution notes](problem-set-06-resource-adequacy-capacity-solutions.md)
- [Computational lab: Resource adequacy, accreditation, and capacity markets](../../../projects/energy-economics/resource-adequacy-capacity/README.md)
- [Problem Set 7: Transmission planning, benefits, and cost allocation](problem-set-07-transmission-planning-cost-allocation.md)
- [Problem Set 7 solution notes](problem-set-07-transmission-planning-cost-allocation-solutions.md)
- [Computational lab: Transmission expansion benefits and cost allocation](../../../projects/power-systems/transmission-expansion-benefits/README.md)
- [Problem Set 8: AC feasibility, losses, and model risk](problem-set-08-ac-feasibility-model-risk.md)
- [Problem Set 8 solution notes](problem-set-08-ac-feasibility-model-risk-solutions.md)
- [Computational lab: AC feasibility of a DC-OPF dispatch](../../../projects/power-systems/ac-feasibility-of-dc-opf/README.md)
- [Final project specification and PJM case](final-project-specification.md)
- [Computational lab: Market power screens and Cournot benchmarks](../../../projects/energy-economics/market-power-screens/README.md)
- [Computational lab: Two-period unit commitment](../../../projects/energy-economics/unit-commitment/README.md)
- [Computational lab: Energy and reserve co-optimization](../../../projects/energy-economics/energy-reserve-cooptimization/README.md)
- [Computational lab: Three-bus DC-OPF](../../../projects/power-systems/three-bus-dc-opf/README.md)

The first assignment is an advanced convex dispatch/KKT exercise. It is not a substitute for the later network-constrained, intertemporal, and institutional modules.

## Planned assessment architecture

The full course should include:
- analytical problem sets for dispatch, LMP, duality, reserve co-optimization, and unit commitment;
- at least two computational assignments with automated tests and benchmark checks;
- one version-specific PJM tariff/manual analysis;
- one market-monitoring or market-power critique;
- a final paper or technical study with reproducible code, sensitivity analysis, and model-risk discussion.

Problem Sets 1–7 cover single-node dispatch and duality, three-bus DC-OPF, joint energy and reserve procurement, unit commitment, market power and mitigation, resource adequacy, accreditation and capacity demand curves, and transmission benefits and cost allocation. Problem 6 of Problem Sets 6 and 7 are primary-source exercises on PJM's capacity market and on FERC and PJM transmission planning rules. Problem Set 8 checks the Problem Set 2 dispatch against the AC power flow equations and ends in a model-risk memo (stage 3). The final project specification sets the version-specific PJM case and the synthesis paper (stage 9). The assessment sequence is therefore drafted end to end; it has not yet been worked through by a learner, so expect corrections on first use. Do not mark this course active or schedule it as required work until the remaining assignments, solution notes, and validation checks are complete.

## Completion standard

The eventual final project should contain a mathematical formulation, reproducible implementation, independent numerical checks, a comparison to actual market rules, and an interpretation of the economic and institutional implications. It must distinguish model output from real market outcomes and identify the conditions under which its conclusions would fail.

## Next step

The next development step is a learner pass through Problem Sets 6–8 to calibrate the hour estimates, followed by an independent review of the solution notes. This course should follow the relevant mathematical foundations in Y2-01 and can be selected after the learner identifies whether the primary research direction is wholesale market design, resource adequacy, transmission, or infrastructure investment. For utility finance and regulation, see [Y2-03 Infrastructure Economics and Utility Investment](../infrastructure-economics-utility-investment/README.md).
