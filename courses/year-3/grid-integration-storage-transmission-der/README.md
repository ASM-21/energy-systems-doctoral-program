# Y3-02: Grid Integration: Storage, Transmission, Demand Response and DER Aggregation

**Status:** Roadmap. This specification is written; no problem sets, worked solutions or course-specific lab extensions are published yet. Do not schedule the course until the Year 2 primary branch is under way.  
**Level:** Advanced graduate / doctoral preparation  
**Prerequisites:** [Y1-01 Power Systems](../../year-1/y1-01-power-systems/README.md) (power flow, feeder constraints), [Y1-03 Markets, Regulation, and PJM](../../year-1/y1-03-markets-regulation-pjm/README.md) (wholesale market institutions, interconnection) and [Y2-04 Electricity Market Design and Optimization](../../year-2/electricity-market-design-optimization/README.md), in particular its Problem Sets 3, 6 and 7 on reserves, resource adequacy and transmission. The probability and stochastic-process modules of [Y2-01](../../year-2/advanced-mathematics-energy-systems/README.md) are assumed. **Diagnostic:** without notes, rework [Y2-04 Problem Set 6](../../year-2/electricity-market-design-optimization/problem-set-06-resource-adequacy-capacity.md) and [Y2-04 Problem Set 7](../../year-2/electricity-market-design-optimization/problem-set-07-transmission-planning-cost-allocation.md), and run the [stochastic resource-adequacy lab](../../../projects/power-systems/stochastic-adequacy/README.md) with a changed seed and explain the change in its LOLE estimate. **Remediation:** a learner who took Y2-02 as the Year 2 primary branch should complete Y2-04 Problem Sets 3, 6 and 7 and their labs first (about 15 hours) before starting.  
**Planned effort:** **45 hours** (40–55 hour planning range); about 11 weeks at 4 hours per week, 9–18 weeks across the program's 3–5 hour weekly budget. Study it as the single primary course for that period.  
**Position in sequence:** Second Year 3 course, after [Y3-01](../climate-economics-policy-evaluation/README.md). It takes the Y2-04 market and adequacy models into a high-renewable system and adds the distribution-system limits that wholesale models omit. It supplies the reliability analysis that the Year 3 comparative study needs and the planning-document skills used in [Y3-03](../energy-institutions-security-industrial-policy/README.md).

## Purpose and scope

The course asks: what does it take, physically and economically, to run a high-renewable grid reliably, and who pays for it? It treats flexibility as the scarce resource and examines four ways of supplying it: storage, transmission, demand response and aggregated distributed energy resources (DER). For each, the learner models the physical service, how a market or planning process values it, and where the valuation fails.

The course covers variability, net load and the declining market value of variable resources; storage in energy, reserve and capacity roles; capacity accreditation of variable and storage resources; transmission planning benefits and regional cost allocation under FERC Orders 1000 and 1920; demand response measurement and baselines; and DER aggregation in wholesale markets under FERC Order 2222, with its distribution-system limits.

**Notation and units.** Power in MW and energy in MWh, with storage described by power rating and duration (for example 100 MW / 400 MWh); state of charge in MWh; round-trip efficiency as a fraction; reliability metrics as LOLE (days/year), LOLH (hours/year) and EUE (MWh/year) with the definition stated each time; accreditation as MW of perfect capacity (ELCC) or as a percentage of nameplate, stated each time; prices in USD/MWh and USD/MW-day with the dollar year stated.

**Excluded.** The course does not cover production-cost or capacity-expansion software, AC dynamic stability studies, protection engineering, or operational training. Frequency response appears only through the reduced-order model of the existing lab. It does not re-teach unit commitment, DC-OPF or the capacity auction (Y2-04), utility revenue requirements (Y2-03) or interconnection queue reform (Y1-03 and the Pennsylvania capstone). Emissions effects of storage and flexible demand use the Y3-01 accounting and are not re-derived. No claim about any actual RTO rule is made without a dated primary source.

## Learning outcomes

By the end, the learner should be able to:

1. Construct net-load duration and ramp distributions from hourly profiles and explain why the market value of a variable resource falls as its share rises.
2. Explain why levelized cost comparisons between intermittent and dispatchable resources mislead, and compute a value-adjusted comparison for a stated price profile.
3. Formulate storage dispatch across energy and reserve products with state-of-charge coupling, and show how storage additions change the price spreads they were valued at.
4. Compute the effective load-carrying capability of solar, wind and storage additions in a probabilistic adequacy model, and explain declining marginal accreditation and its dependence on the reliability metric.
5. Quantify the benefits of a transmission upgrade under several metrics and scenarios, and compare how beneficiary-pays, postage-stamp and hybrid allocation rules distribute its cost.
6. Interpret the planning and cost-allocation requirements of FERC Orders 1000 and 1920 from the orders themselves, recording docket, effective date and later rehearing orders.
7. Estimate demand response load reductions with at least two baseline methods, quantify baseline bias, and explain when a randomized or quasi-experimental design is needed.
8. Explain what FERC Order 2222 requires of RTO and ISO market rules, and model how a distribution-level export limit or dynamic operating envelope constrains what an aggregation can offer.
9. Integrate reliability, cost and allocation results for one storage or transmission case into a technical memo with a sensitivity analysis on the parameters that drive the answer.
10. Critique a public planning or reliability assessment, separating its findings from its assumptions and identifying what it cannot show.

## Learning sequence

| Stage | Topic | Required activity | Evidence |
|---|---|---|---|
| 1 | Variability and the value of flexibility | Joskow (2011); Hirth (2013) | PS1 |
| 2 | Storage in energy, reserve and capacity roles | MIT (2022) Chapters 6 and 8; FERC Order 841 | PS2, LAB2 |
| 3 | Accreditation of variable and storage resources | NERC 2025 LTRA; adequacy labs | PS3, LAB1 |
| 4 | Transmission benefits and cost allocation | FERC Orders 1000 and 1920; DOE (2023) Needs Study | PS4, CASE |
| 5 | Demand response measurement | Baseline methods; randomized experiments lab | PS5 |
| 6 | DER aggregation and distribution limits | FERC Order 2222; flexible interconnection lab | PS6, LAB3 |
| 7 | Synthesis | Accreditation study and technical memo | COURSE, SYN |

Stages 1–2 establish the economic value of flexibility; stage 3 the reliability value; stage 4 the network and allocation question; stages 5–6 the demand side and distribution limits; stage 7 integrates. Stage 3 depends on the Y2-04 resource-adequacy material, stage 4 on Y2-04 Problem Set 7 and stage 5 on the Y2-02 or Y1-04 treatment of experiments. The rows are stages, not calendar weeks.

## Core materials

All items below were verified 2026-12-25 against the publisher, journal or issuing agency page. Journal articles may require purchase or institutional access; agency documents and the MIT study are free.

**Required**

- Joskow, Paul L. "Comparing the Costs of Intermittent and Dispatchable Electricity Generating Technologies." *American Economic Review* 101(3), 238–241 (2011). [AEA](https://www.aeaweb.org/articles?id=10.1257%2Faer.101.3.238). DOI 10.1257/aer.101.3.238.
- Hirth, Lion. "The Market Value of Variable Renewables: The Effect of Solar Wind Power Variability on Their Relative Price." *Energy Economics* 38, 218–236 (2013). [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0140988313000285). DOI 10.1016/j.eneco.2013.02.004.
- MIT Energy Initiative. *The Future of Energy Storage: An Interdisciplinary MIT Study*. Massachusetts Institute of Technology, May 2022. [MITEI publication page](https://energy.mit.edu/publication/the-future-of-energy-storage/). Read the executive summary, Chapter 6 ("Modeling storage in high VRE systems") and Chapter 8 ("Governance of decarbonized power systems with storage"); the technology chapters (2–5) are optional.

**Required primary sources (time-sensitive; accessed 2026-12-25)**

- FERC Order No. 841, *Electric Storage Participation in Markets Operated by Regional Transmission Organizations and Independent System Operators*, 162 FERC ¶ 61,127, Dockets RM16-23-000 and AD16-20-000, issued February 15, 2018; published 83 FR 9580 (March 6, 2018); effective June 4, 2018. [FERC order page](https://www.ferc.gov/media/order-no-841); [Federal Register](https://www.federalregister.gov/documents/2018/03/06/2018-03708/electric-storage-participation-in-markets-operated-by-regional-transmission-organizations-and).
- FERC Order No. 2222, *Participation of Distributed Energy Resource Aggregations in Markets Operated by Regional Transmission Organizations and Independent System Operators*, 172 FERC ¶ 61,247, Docket RM18-9-000, issued September 17, 2020; published 85 FR 67094 (October 21, 2020); effective December 21, 2020. [FERC order PDF](https://www.ferc.gov/sites/default/files/2020-09/E-1_0.pdf); [Federal Register](https://www.federalregister.gov/documents/2020/10/21/2020-20973/participation-of-distributed-energy-resource-aggregations-in-markets-operated-by-regional). Check FERC [eLibrary](https://elibrary.ferc.gov/) for later orders in the same docket and record which ones you rely on, and record each RTO's compliance status from its own filings, because implementation dates differ by region.
- FERC Order No. 1000, *Transmission Planning and Cost Allocation by Transmission Owning and Operating Public Utilities*, 136 FERC ¶ 61,051, Docket RM10-23-000, issued July 21, 2011; published 76 FR 49842 (August 11, 2011); effective October 11, 2011. [FERC order PDF](https://www.ferc.gov/sites/default/files/2020-06/Order-1000.pdf); [Federal Register notice](https://www.ferc.gov/sites/default/files/2020-05/fr-notice_0.pdf). Rehearing and clarification orders followed in the same docket; find them in FERC [eLibrary](https://elibrary.ferc.gov/) and record which ones you rely on.
- FERC Order No. 1920, *Building for the Future Through Electric Regional Transmission Planning and Cost Allocation*, 187 FERC ¶ 61,068, Docket RM21-17-000, issued May 13, 2024; published 89 FR 49280 (June 11, 2024); effective August 12, 2024; modified on rehearing by Order No. 1920-A, 189 FERC ¶ 61,126 (November 21, 2024) and Order No. 1920-B (April 11, 2025). [FERC explainer](https://www.ferc.gov/explainer-transmission-planning-and-cost-allocation-final-rule); [Federal Register](https://www.federalregister.gov/documents/2024/06/11/2024-10872/building-for-the-future-through-electric-regional-transmission-planning-and-cost-allocation). Check FERC and the relevant court docket for compliance deadlines and any pending appeal before relying on the rule as settled.
- North American Electric Reliability Corporation. *2025 Long-Term Reliability Assessment*. January 2026; assessment period 2026–2035. [NERC PDF](https://www.nerc.com/globalassets/our-work/assessments/nerc_ltra_2025.pdf). NERC publishes a new assessment roughly annually; use the latest and record its edition.

**Recommended**

- U.S. Department of Energy. *National Transmission Needs Study*. October 2023. [DOE PDF](https://www.energy.gov/sites/default/files/2023-12/National%20Transmission%20Needs%20Study%20-%20Final_2023.12.1.pdf).

For any RTO-specific rule used in the CASE or the final project, cite the tariff or manual section by title, revision, effective date and access date, as in the Y2-04 final project.

## Planned problem sets

None of these is written yet. Each will follow the Y2-04 pattern: analytical problems, a computational problem using an existing lab, a primary-source problem, and worked solutions whose numbers come from code that was run.

**PS1. Variability, net load and the value of flexibility.** From synthetic hourly load, wind and solar profiles, build net-load duration curves and ramp distributions at rising renewable shares. Compute each resource's value factor (generation-weighted price over average price) in a simple merit-order price model and show its decline with share. Use Joskow (2011) and Hirth (2013) to explain why levelized cost alone misranks resources, and compute a value-adjusted comparison for two technologies.

**PS2. Storage in energy, reserve and capacity roles.** Extend the battery arbitrage model with a reserve product and state-of-charge headroom, and show the opportunity cost that links energy and reserve prices. Add storage capacity in steps and measure how much of the arbitrage spread it erases. Use the frequency-response lab to show why fast response from inverter-based storage matters after a contingency, within that model's stated limits. Close with a primary-source problem on what Order 841 requires a storage participation model to allow.

**PS3. Capacity accreditation of variable and storage resources.** With the resource-adequacy lab, compute marginal and average ELCC for successive solar tranches and for 2-, 4- and 8-hour storage, and show that the order of addition changes each resource's accreditation. With the stochastic adequacy lab, show how persistent weather regimes change the answer compared with independent hours. Compare LOLE, LOLH and EUE as accreditation targets, and read the NERC 2025 LTRA to identify which of its risk findings depend on accreditation assumptions.

**PS4. Transmission benefits and regional cost allocation.** Extend the transmission-expansion lab to add a third benefit (avoided capacity or reduced adequacy risk) and a scenario weighting, then rank two candidate upgrades under single-metric and multi-metric tests. Allocate the chosen upgrade's revenue requirement under beneficiary-pays, postage-stamp and hybrid rules and show who changes from net gainer to net payer. The primary-source problem compares what Orders 1000 and 1920 require of benefit metrics, planning horizons and state involvement, citing paragraphs.

**PS5. Demand response measurement and baselines.** On synthetic customer interval data with a known true reduction, estimate event-day reductions with an averaging baseline (highest X of Y days), a day-of adjustment and a regression baseline, and measure each method's bias, including the bias from event selection on hot days. Then design a randomized evaluation with the randomized-experiments lab and compute its minimum detectable effect. Discuss when wholesale demand response compensation and retail rate savings double-count the same reduction.

**PS6. DER aggregation and distribution-system limits.** Build a synthetic aggregation of rooftop solar, batteries and flexible load, and compute the wholesale offer it could make with no distribution limit. Impose feeder limits from the flexible-interconnection lab (fixed, scheduled and dynamic export envelopes) and from a hosting-capacity screen, and measure how much of the offer survives. The primary-source problem identifies what Order 2222 leaves to distribution utilities and state regulators, and how double-counting between retail and wholesale programs is handled.

## Required assessments

| ID | Assignment | Planned hours | Assignment link | Solution / status |
|---|---|---:|---|---|
| PS1 | Variability, net load and the value of flexibility | 3 | Not yet published | Not yet published |
| PS2 | Storage in energy, reserve and capacity roles | 4 | Not yet published | Not yet published |
| PS3 | Capacity accreditation of variable and storage resources | 4 | Not yet published | Not yet published |
| PS4 | Transmission benefits and regional cost allocation | 4 | Not yet published | Not yet published |
| PS5 | Demand response measurement and baselines | 4 | Not yet published | Not yet published |
| PS6 | DER aggregation and distribution-system limits | 3 | Not yet published | Not yet published |
| LAB1 | Accreditation extension of the [resource-adequacy](../../../projects/energy-economics/resource-adequacy-capacity/README.md) and [stochastic adequacy](../../../projects/power-systems/stochastic-adequacy/README.md) labs | 3 | Extension not yet written | Existing lab tests pass; extension tests not yet written |
| LAB2 | Storage energy-and-reserve extension of the [battery arbitrage lab](../../../projects/energy-economics/storage-arbitrage/README.md) | 2 | Extension not yet written | Existing lab tests pass; extension tests not yet written |
| LAB3 | Aggregation extension of the [flexible interconnection lab](../../../projects/power-systems/flexible-interconnection/README.md) | 2 | Extension not yet written | Existing lab tests pass; extension tests not yet written |
| CASE | Transmission or storage project case from public planning documents | 4 | Specified below | Rubric below |
| SYN | Concept map and self-assessment | 2 | Specified below | Self-assessed against the [program rubric](../../../ACADEMIC_STANDARDS.md) |
| COURSE | Capacity-accreditation study and technical memo | 10 | Specified below | Rubric below |

Total planned effort: **45 hours** (3 + 4 + 4 + 4 + 4 + 3 + 3 + 2 + 2 + 4 + 2 + 10). This is a planning estimate built from the assessments above. It is not yet in [progress/course-tracker.csv](../../../progress/course-tracker.csv), which currently lists Year 1 only; add the row when the course moves from Roadmap to Planned, and recalibrate after the first learner pass. Learners who need the Y2-04 remediation above should add its hours separately.

**Course weights (internal self-assessment, not grades):** problem sets 35%; labs 15%; CASE 10%; final study and memo 35%; concept map and self-assessment 5%.

**Outcome coverage:** outcomes 1 and 2 in PS1; 3 in PS2 and LAB2; 4 in PS3, LAB1 and COURSE; 5 and 6 in PS4 and CASE; 7 in PS5; 8 in PS6 and LAB3; 9 in CASE and COURSE; 10 in PS3, CASE and COURSE.

**CASE (4 hours).** Pick one public transmission project or one storage procurement from an RTO or ISO planning cycle, a state commission order or the DOE (2023) Needs Study. Write a 1,500–2,000 word case that states the need the project was justified by, the benefit metrics and scenarios used, the cost estimate and allocation, the decision and its date, and one assumption whose change would alter the decision. Use only public documents, cited by title, docket or version, date and access date.

## Computational and empirical work

All three extensions reuse tested labs. Their data are synthetic; none represents an actual RTO, utility or feeder.

- **LAB1: accreditation.** The [resource-adequacy lab](../../../projects/energy-economics/resource-adequacy-capacity/README.md) (exact capacity outage tables, LOLE/LOLH/EUE, load-carrying ELCC; standard library) and the [stochastic adequacy lab](../../../projects/power-systems/stochastic-adequacy/README.md) (Markov weather regimes, Monte Carlo LOLE/EUE; standard library). The extension adds a storage dispatch rule inside the outage calculation and an ordered-addition ELCC sweep. Planned tests: ELCC of a perfectly available unit equals its rating; marginal ELCC of successive identical solar tranches is non-increasing; Monte Carlo LOLE converges to the exact value for independent hours within its reported standard error. A two-state outage model with a fixed load shape omits correlated outages, fuel limits and imports.
- **LAB2: storage.** The [battery arbitrage lab](../../../projects/energy-economics/storage-arbitrage/README.md) (LP with efficiency, degradation cost and terminal state of charge; NumPy and SciPy), with the [energy and reserve co-optimization lab](../../../projects/energy-economics/energy-reserve-cooptimization/README.md) as the pattern for the reserve constraint. Planned tests: with a zero reserve price the extension reproduces the original arbitrage schedule; reserve plus discharge never exceeds power rating; state of charge supports the reserve held. The [frequency response lab](../../../projects/power-systems/frequency-response-dynamics/README.md) is used as is in PS2.
- **LAB3: aggregation.** The [flexible interconnection lab](../../../projects/power-systems/flexible-interconnection/README.md) (fixed, scheduled and dynamic export limits; SciPy HiGHS), with the [radial hosting-capacity screen](../../../projects/power-systems/radial-der-hosting-capacity/README.md) for feeder limits. The extension sums several customers into one offer and reports offer reduction by envelope type. Planned tests: with unlimited headroom the aggregate offer equals the sum of individual offers; a tighter envelope never increases the offer.

PS4 extends the [transmission expansion benefits lab](../../../projects/power-systems/transmission-expansion-benefits/README.md), and the [stochastic and robust capacity planning lab](../../../projects/energy-economics/stochastic-robust-capacity-planning/README.md) is available for a planning-under-uncertainty sensitivity in the final project. PS5 uses the [randomized experiments lab](../../../projects/econometrics/randomized-experiments/README.md). A passing test suite shows that the code computes what it states; it does not establish that a teaching model's accreditation or benefit numbers apply to a real system.

## Final project and assessment

**Question.** How much firm capacity does one storage or renewable addition provide in a stated system, how sensitive is that value to the reliability metric, weather correlation and the existing resource mix, and what does the answer imply for how the resource should be accredited and paid? The learner may instead study a transmission upgrade's reliability benefit using the same structure.

**Minimum deliverables.**

1. An accreditation study built on LAB1: base case, ordered-addition ELCC, and at least three sensitivities (reliability metric, weather persistence, storage duration or existing mix), with one independent check (an analytical special case or the exact-versus-Monte Carlo comparison).
2. A 2,500–3,500 word technical memo: question, model and its omissions, results, sensitivity, a comparison with how one named RTO or ISO currently accredits the resource class (cited by document, revision, effective date and access date), and implications for payment and allocation.
3. A reproducibility package: code with tests, a parameter register stating which inputs are synthetic and which come from a public source, and every figure and table regenerated from code.

**Limits on claims.** A teaching-model ELCC is not an RTO accreditation value and must not be presented as one. Differences from an actual RTO method are to be explained, not resolved by tuning parameters until the numbers match.

**Rubric weights (self-assessment).**

| Criterion | Weight | Meets the standard when |
|---|---:|---|
| Question and scope | 10% | One resource, one system, one stated quantity |
| Formulation | 15% | Reliability metric, outage model, storage rule and omissions stated |
| Implementation and reproducibility | 15% | Tests pass; clean-clone rerun reproduces every number |
| Analysis and independent check | 20% | Base case, at least three sensitivities, one independent check |
| Rule comparison | 15% | Actual accreditation method cited by dated document and section; differences explained |
| Interpretation | 15% | Payment and allocation implications follow from results; model output not presented as a market outcome |
| Communication | 10% | Memo is decision-useful for a technical reader |

The work must also meet the [program rubric](../../../ACADEMIC_STANDARDS.md): at least 18/24 with no zero in technical rigor, evidence or reproducibility.

## Completion gate

The course is complete only when all of the following exist as the learner's own work:

- PS1–PS6 attempted before their solutions were consulted, then corrected, with corrections kept;
- LAB1–LAB3 extensions run from a clean clone with tests passing;
- the CASE, the accreditation study, the technical memo and the reproducibility package;
- a concept map linking flexibility value, accreditation, transmission benefits and distribution limits;
- a self-assessment against the program rubric naming the weakest outcome and the evidence for that judgment;
- actual hours and evidence links recorded in [progress/course-tracker.csv](../../../progress/course-tracker.csv) once the course row exists.

Reading the materials or the solutions does not count as completion.

## Next step

Proceed to [Y3-03 Energy institutions, security, and industrial policy](../energy-institutions-security-industrial-policy/README.md). It uses this course's planning-document and transmission cost-allocation work when studying contested proceedings and federal-state jurisdiction, and its reliability modeling when assessing equipment supply-chain risk. Before advancing, the learner should be able to explain, from their own PS3 and final study, why the same storage resource can receive different accreditation under different reliability metrics and resource mixes. Return to the [Year 3 guide](../README.md) for the full sequence.
