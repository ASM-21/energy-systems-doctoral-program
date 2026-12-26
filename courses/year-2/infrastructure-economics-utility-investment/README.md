# Y2-03 — Infrastructure Economics and Utility Investment

**Status:** Planned. Problem Sets 1–6 with worked solutions or an assessment guide, a tested computational companion, and the final synthesis specification are available. The course is not activated until the companion and the Problem Set 5 case have been independently reviewed (see the completion gate).  
**Level:** Graduate / applied regulatory economics  
**Prerequisites:** Y1-02 Energy Economics and Y1-03 Markets, Regulation, and PJM or equivalent; introductory corporate finance, calculus, and statistics.  
**Planned effort:** 30–40 hours over approximately 10–16 weeks at 2.5–3 hours per week, studied as the primary course within the total 3–5 hour weekly program budget.  
**Position in sequence:** Applied bridge between energy economics, utility regulation, infrastructure capital planning, and investment policy.

## Course question

How should a regulated utility evaluate, finance, propose, and operate long-lived infrastructure when costs, benefits, risks, and decision rights are distributed across customers, shareholders, regulators, and the wider power system?

This course treats the utility as both an engineering organization and a regulated investment institution. It does not assume that an accounting return is equivalent to economic value, that a proposed project is prudent because it is technically feasible, or that a lower unit cost necessarily produces a lower customer bill.

## Learning outcomes

By the end of the course, the learner should be able to:

1. Reconstruct a simplified revenue requirement from operating expenses, depreciation, taxes, rate base, and allowed return.
2. Explain how original cost, accumulated depreciation, construction work in progress, and used-and-useful standards affect regulated rate base.
3. Calculate WACC and distinguish the cost of capital from the allowed return established in a regulatory proceeding.
4. Explain the regulatory lag and incentive properties of cost-of-service regulation, formula rates, performance-based mechanisms, and multi-year rate plans.
5. Compare fixed, volumetric, demand, time-of-use, and dynamic rate designs using cost causation, efficiency, equity, and revenue adequacy.
6. Evaluate utility investment under uncertainty using discounted cash flow, scenario analysis, sensitivity analysis, and real-options reasoning.
7. Distinguish project costs, revenue requirements, customer bill impacts, societal benefits, and transfers between parties.
8. Analyze who bears construction, utilization, technology, regulatory, and stranded-asset risk.
9. Read a rate case or utility filing with a traceable evidence hierarchy, separating testimony, settlement proposals, commission findings, and operative orders.
10. Produce a transparent investment and regulatory analysis with reproducible calculations and a limitations statement.

## Course sequence

| Module | Topic | Assessment | Approx. effort |
|---|---|---|---:|
| 1 | Utility financial statements and regulatory accounting | Problem Set 1 | 1–2 h |
| 2 | Rate base, depreciation, and revenue requirement | Problem Set 1 | 2 h |
| 3 | Capital structure, WACC, and allowed return | Problem Set 1 | 2 h |
| 4 | Cost allocation and rate design | Problem Set 2 | 3–4 h |
| 5 | Regulatory incentives, lag, and performance regulation | Problem Set 3 | 3–4 h |
| 6 | Capital budgeting, uncertainty, and real options | Problem Set 4 | 3–4 h |
| 7 | Distribution investment, DER, and cost recovery: the public docket case | Problem Set 5 | 5–7 h |
| 8 | Allocator choice, bill distributions, and investment deferral | Problem Set 6 | 4–5 h |
| 9 | Regulatory filing analysis and synthesis | Final synthesis | 7–10 h |
| | **Total** | | **30–40 h** |

Module 1–3 hours include the readings; Problem Set 1 (3–4 hours) is the assessment for all three.

## Core analytical framework

A simplified annual revenue requirement can be written as:

`RR = OPEX + DEP + TAX + rB - REV_{other}`

where OPEX is allowed operating expense, DEP is depreciation, TAX is applicable tax expense, `r` is the allowed rate of return, `B` is the relevant rate base, and `REV_other` represents other revenues or credits recognized in the simplified model.

This identity is a teaching model, not a universal tariff formula. Actual jurisdictional accounting can include income-tax normalization, accumulated deferred income taxes, working capital, regulatory assets and liabilities, cost-of-service adjustments, riders, and other details. The learner must identify the accounting and legal treatment used in the actual proceeding.

The weighted average cost of capital is commonly represented as:

`WACC = w_d k_d (1-T) + w_e k_e`

for a simplified debt/equity capital structure with tax-deductible interest. Regulatory return methodologies and tax treatment vary. Do not substitute a textbook WACC for the commission-authorized return without examining the record and order.

## Problem sets and evidence

- [Problem Set 1: Revenue requirement, rate base, and WACC](problem-set-01-revenue-requirement.md)
- [Problem Set 1 solution notes](problem-set-01-revenue-requirement-solutions.md)
- [Problem Set 2: Cost allocation and retail rate design](problem-set-02-cost-allocation-rate-design.md)
- [Problem Set 2 solution notes](problem-set-02-cost-allocation-rate-design-solutions.md)
- [Problem Set 3: Regulatory lag, incentives, and performance regulation](problem-set-03-regulatory-lag-incentives.md)
- [Problem Set 3 solution notes](problem-set-03-regulatory-lag-incentives-solutions.md)
- [Problem Set 4: Utility capital budgeting under uncertainty](problem-set-04-capital-budgeting-uncertainty.md)
- [Problem Set 4 solution notes](problem-set-04-capital-budgeting-uncertainty-solutions.md)
- [Problem Set 5: Pennsylvania distribution investment and DER integration case](problem-set-05-pennsylvania-distribution-investment-case.md)
- [Problem Set 5 assessment guide](problem-set-05-pennsylvania-distribution-investment-case-guide.md)
- [Problem Set 6: Allocator choice, bill distributions, and investment deferral](problem-set-06-allocators-bills-deferral.md)
- [Problem Set 6 solution notes](problem-set-06-allocators-bills-deferral-solutions.md)
- [Final synthesis specification](final-synthesis-specification.md)
- [Computational companion: utility regulatory economics](../../../projects/energy-economics/utility-regulatory-economics/README.md)

The Pennsylvania distribution investment case is specified with a detailed evidence rubric. Problem Set 6 uses the companion's extensions on a synthetic three-class system to show how much allocator and classification choices move class revenue, which customers inside a class see bill increases, and when deferring a lumpy upgrade pays. The final synthesis integrates the Problem Set 5 case, its source and risk registers, and the tested model into one memo. Each assignment distinguishes accounting identities from economic welfare claims.

## Recommended references

- Kahn, Alfred E. *The Economics of Regulation: Principles and Institutions*. MIT Press, 1988 reprint. Foundational treatment of regulation, cost allocation, and incentives.
- Bonbright, James C., Albert L. Danielsen, and David R. Kamerschen. *Principles of Public Utility Rates*. Public Utilities Reports, 1988. Classic treatment of rate design and regulatory principles.
- Phillips, Charles F. *The Regulation of Public Utilities: Theory and Practice*. Public Utilities Reports, 1993.
- Joskow, Paul L. “Incentive Regulation in Theory and Practice: Electricity Distribution and Transmission Networks.” In *Economic Regulation and Its Reform: What Have We Learned?*, University of Chicago Press, 2014.
- FERC, *Uniform System of Accounts Prescribed for Public Utilities and Licensees*, 18 CFR Part 101: https://www.ecfr.gov/current/title-18/chapter-I/subchapter-C/part-101
- NARUC, *Electric Utility Cost Allocation Manual*, 1992. Use as a methodological reference, not as a substitute for the applicable state commission's rules.
- Lazar, Jim, Paul Chernick, William Marcus, and Mark LeBel. *Electric Cost Allocation for a New Era: A Manual*. Regulatory Assistance Project, January 2020. A more recent methods manual; like NARUC's, it describes arguments, not rules.
- Dixit, Avinash K., and Robert S. Pindyck. *Investment under Uncertainty*. Princeton University Press, 1994. The standard treatment of irreversible investment and the option to wait (Problem Set 6).

## Research and practical relevance

The course's applied work should use public commission dockets, utility annual reports, FERC Form 1, EIA data, tariff sheets, and publicly available planning documents. A Pennsylvania case may examine how distribution investment is proposed, reviewed, allocated, and recovered, but must distinguish a utility's public filings from internal utility information. Never use confidential customer, operational, or employer data.

## Computational and empirical work

A standard-library Python companion implements separate cost-pool allocation, three-part tariff arithmetic, representative bills, simplified regulatory-incentive comparisons, annuity factors, and scenario-weighted NPV. Its Problem Set 6 extensions add class demand determinants and alternative allocators (1CP, 4CP, 12CP, NCP, average and excess) with minimum-system and zero-intercept classification, bill-change distributions over a seeded synthetic customer sample, and a build-or-wait deferral model solved exactly on a binomial load lattice and checked by path enumeration and seeded Monte Carlo. Unit tests check reconciliation to the revenue requirement, brute-force recomputations and seed reproducibility. It is a synthetic teaching model, not a tariff engine or rate-case accounting system. Further work could add metered interval data from public sources, a second source of uncertainty in the deferral model, and non-wires alternatives.

Useful public sources include [FERC Form 1](https://www.ferc.gov/industries-data/electric/general-information/electric-industry-forms/form-1), [EIA electricity data](https://www.eia.gov/electricity/data/), and the [Pennsylvania PUC](https://www.puc.pa.gov/). The applied case must identify the proceeding's legal status and test year, and must not use confidential employer or customer records.

## Assessment architecture

| Assessment | Weight | Course modules |
|---|---:|---|
| Problem Set 1: Revenue requirement, rate base, and WACC | 10% | 1–3 |
| Problem Set 2: Cost allocation and rate design | 10% | 4 |
| Problem Set 3: Regulatory lag and performance regulation | 10% | 5 |
| Problem Set 4: Capital budgeting under uncertainty | 10% | 6 |
| Problem Set 5: Pennsylvania distribution investment case | 20% | 7 |
| Problem Set 6: Allocator choice, bill distributions, and deferral | 10% | 8 |
| Final synthesis: investment and regulatory memo | 30% | 9 |
| **Total** | **100%** | |

The weights are the planned grading architecture for the complete course. Problem Sets 1–4 and 6 test transferable analytical methods; Problem Set 5 is the applied case, and the final synthesis turns it into the course's completion memo, scored with its own [rubric](final-synthesis-specification.md#rubric). A submission must meet the [program rubric](../../../ACADEMIC_STANDARDS.md), regardless of numerical score. The course is not activated until the case materials and computational companion pass review.

## Assessment standard

A strong submission:
- defines the regulatory jurisdiction and relevant test year;
- cites primary source documents and identifies their legal status;
- reconciles units, dollars, years, and nominal/real assumptions;
- makes each calculation reproducible;
- separates accounting treatment from economic interpretation;
- tests sensitivity to major assumptions;
- identifies who pays, who benefits, and who bears downside risk;
- states what the available evidence cannot establish.

## Completion evidence

Submit a revenue-requirement workbook or script, a short rate-design comparison, a source register for one public regulatory proceeding, and the 2,000–3,000 word investment and regulatory memo specified in the [final synthesis](final-synthesis-specification.md). A model without a clear institutional interpretation is incomplete.


## Completion gate

The course remains planned until the computational companion is independently reviewed, the Pennsylvania case has a completed exemplar or instructor-quality benchmark, and the final synthesis specification and workload have been reviewed. When activated, completion should require:
- all required problem sets attempted and corrected;
- a reproducible revenue-requirement and rate-design model;
- a primary-source review of one public rate proceeding;
- a sensitivity analysis that identifies who bears material risks;
- a 2,000–3,000 word investment/regulatory memo that passes the [final synthesis rubric](final-synthesis-specification.md#rubric);
- a self-assessment against the [program rubric](../../../ACADEMIC_STANDARDS.md).

The currently published Problem Sets 1–6 and the synthesis specification are assessment materials, not evidence that the course is ready or that any learner has completed it.

## Next step

Complete the Pennsylvania case using a current public docket, work Problem Set 6, then integrate the calculations into the single source-traceable memo the [final synthesis](final-synthesis-specification.md) specifies. Then use the [Y2-04 market-design sequence](../electricity-market-design-optimization/README.md) or the Year 2 research capstone to integrate engineering constraints, market outcomes, and utility investment incentives. This course remains planned until its assessment set, companion and applied case have been reviewed.
