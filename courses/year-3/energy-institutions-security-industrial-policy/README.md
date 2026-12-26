# Y3-03: Energy Institutions, Security, and Industrial Policy

**Status:** Roadmap. This specification is written; no problem sets, worked solutions or course-specific lab extensions are published yet. Do not schedule the course until the Year 2 primary branch is under way.  
**Level:** Advanced graduate / doctoral preparation  
**Prerequisites:** [Y1-03 Markets, Regulation, and PJM](../../year-1/y1-03-markets-regulation-pjm/README.md) (wholesale and retail institutions, public regulatory sources) and [Y2-03 Infrastructure Economics and Utility Investment](../../year-2/infrastructure-economics-utility-investment/README.md) (revenue requirements, cost allocation, regulatory filings). [Y3-01](../climate-economics-policy-evaluation/README.md) supplies the evidence standard for policy claims and [Y3-02](../grid-integration-storage-transmission-der/README.md) the planning-document and cost-allocation work; take this course after both. The graph-theory module of [Y2-01](../../year-2/advanced-mathematics-energy-systems/README.md) is assumed for the resilience work. **Diagnostic:** without notes, rework [Y1-03 Problem Set 6](../../year-1/y1-03-markets-regulation-pjm/problem-set-06-pa-interconnection-outcomes.md) and [Y2-03 Problem Set 5](../../year-2/infrastructure-economics-utility-investment/problem-set-05-pennsylvania-distribution-investment-case.md), and run the [network-flow resilience lab](../../../projects/power-systems/network-flow-resilience/README.md) with its contingency experiment, explaining why maximum flow falls while the graph stays connected. **Remediation:** if the network-flow result cannot be explained, work [Y2-01 Problem Set 7](../../year-2/advanced-mathematics-energy-systems/problem-set-07-graph-theory-network-flows.md) first; a learner who skipped Y2-03 should complete its Problem Sets 1, 2 and 5 (about 15 hours) before starting.  
**Planned effort:** **40 hours** (35–50 hour planning range); about 10 weeks at 4 hours per week, 8–17 weeks across the program's 3–5 hour weekly budget. Study it as the single primary course for that period.  
**Position in sequence:** Third and last Year 3 course. It moves from the economics and engineering of the transition to the institutions that decide what gets built, and it carries the Year 3 output: the comparative policy study with distributional and reliability analysis set in the [four-year roadmap](../../../ROADMAP.md). It feeds the Year 4 specialization.

## Purpose and scope

The course asks: how do federal and state institutions, supply chains and security concerns shape what gets built? Year 1 and Year 2 treat regulators and markets as rule sets to be modeled. This course treats them as decision-makers with limited jurisdiction, contested records and political constraints, and asks the learner to explain an outcome from the primary record rather than from commentary.

The course covers the federal and state jurisdictional split under the Federal Power Act and how courts have drawn it; how a state commission decides a contested case (parties, burden of proof, the evidentiary record, settlement and appeal); critical infrastructure resilience, screened with network-flow methods and valued with expected unserved energy; supply chains for grid equipment and clean-energy manufacturing, with large power transformers as the worked case; and industrial policy, where the learner states the market-failure argument, the evidence it needs and what the evidence shows.

**Notation and units.** Network capacities and flows in MW; unserved energy in MWh and expected unserved energy (EUE) in MWh/year with the event set stated; value of lost load (VOLL) in USD/MWh with the dollar year stated; lead times in weeks or months as the source reports them; import shares as fractions of domestic consumption in a stated year; subsidies in USD per unit of output or per MWh with the dollar year stated.

**Excluded.** The course does not teach law: it reads statutes, orders and opinions as primary sources for what an institution may decide, and does not give legal advice or predict litigation. It does not cover cybersecurity engineering, classified threat information or Critical Energy/Electric Infrastructure Information (CEII); work uses public documents only. It does not re-teach revenue requirements or rate design (Y2-03), market clearing or transmission cost allocation (Y2-04, Y3-02), or program evaluation methods (Y2-02, Y3-01); it applies them. Trade law, tariffs on imports and international negotiations appear only as inputs to a supply-chain case. No employer's or utility's nonpublic information may be used; utility examples use generic labels such as EDC-01, as the [Pennsylvania capstone](../../../projects/policy-analysis/pa-distribution-interconnection-capstone/README.md) does.

## Learning outcomes

By the end, the learner should be able to:

1. Map the elements of a stated program (a demand response product, a state resource procurement, a DER aggregation, a distribution interconnection rule) onto the Federal Power Act jurisdictional line, naming the deciding regulator for each element and citing the statutory text and the relevant Supreme Court reasoning.
2. Explain how a state commission decides a contested case, including who may intervene, who bears the burden of proof, what the record contains, how a settlement is evaluated and how a decision is appealed.
3. Build an evidence table from a public docket that separates filed positions, testimony, settlement terms and the commission's findings, and trace each finding to the record.
4. Formulate a transmission or distribution resilience screen as a maximum-flow problem on a synthetic network, enumerate single and double contingencies, and distinguish connectivity, deliverable capacity and AC-feasible transfer as metrics.
5. Value resilience investments with expected unserved energy and a stated VOLL, test sensitivity to event probabilities, and explain why low-probability, high-consequence events limit expected-value reasoning.
6. Quantify supply-chain exposure for a grid component from public data (lead time, import share, single-source inputs) and model how a spare-equipment pool changes the probability and duration of an unrecovered outage.
7. State the market-failure arguments for industrial policy, the evidence each requires, and test one competitiveness or job-creation claim against public data.
8. Critique an ex ante model of a clean-energy subsidy program after a statutory change, separating results that depended on the changed provisions from structure that still holds.
9. Write a comparative policy study across two jurisdictions or two instruments that reports distributional and reliability effects with their uncertainty.
10. Cite statutes, orders, opinions and reports with version or release point, effective or decision date and access date, and flag every conclusion that depends on a rule that may change.

## Learning sequence

| Stage | Topic | Required activity | Evidence |
|---|---|---|---|
| 1 | Federal and state jurisdiction | 16 U.S.C. § 824; *FERC v. EPSA* (2016); Lazar (2016) Chapters 3–5 | PS1 |
| 2 | How commissions decide contested cases | Lazar (2016) Chapters 6–7 and 24; docket selection | PS2, DOCKET |
| 3 | Resilience of critical infrastructure | National Academies (2017); network-flow lab extension | PS3, LAB1 |
| 4 | Supply chains for grid equipment | DOE (2022) transformer review; IEA (2023); spares model | PS4, LAB2 |
| 5 | Industrial policy and competitiveness | Juhász, Lane and Rodrik (2024); Bistline, Mehrotra and Wolfram (2023); P.L. 119-21 | PS5 |
| 6 | Synthesis | Comparative policy study | COURSE, SYN |

Stages 1–2 establish who decides and how; stages 3–4 the physical and supply risks that institutions respond to; stage 5 the economic case for intervention; stage 6 integrates them into the Year 3 output. Stage 2 depends on the Y2-03 filing analysis, stage 3 on Y2-01 Problem Set 7, and stage 5 on the Y3-01 evaluation standard. The DOCKET study runs alongside stages 2–4 because a docket takes calendar time to read. The rows are stages, not calendar weeks.

## Core materials

All items below were verified 2026-12-25 against the publisher, court, agency or official code page. Journal articles may require purchase or institutional access; the statute, opinion, agency reports, the RAP guide and the National Academies report are free to read.

**Required**

- Lazar, Jim. *Electricity Regulation in the US: A Guide*. 2nd ed. Regulatory Assistance Project, July 2016. [RAP publication page](https://www.raponline.org/knowledge-center/electricity-regulation-in-the-us-a-guide-2/). Free download. Read Chapters 3–7 (industry structure, the commissions, what the regulator regulates, participation in the regulatory process, procedural elements of state tariff proceedings) and Chapter 24; Chapters 8–10 on rates overlap Y2-03 and are optional.
- National Academies of Sciences, Engineering, and Medicine. *Enhancing the Resilience of the Nation's Electricity System*. Washington, DC: The National Academies Press, 2017. [NAP catalog page](https://www.nap.edu/catalog/24836). DOI 10.17226/24836. Free to read online in the NAP OpenBook reader.
- Juhász, Réka, Nathan Lane, and Dani Rodrik. "The New Economics of Industrial Policy." *Annual Review of Economics* 16, 213–242 (2024). [Annual Reviews](https://www.annualreviews.org/content/journals/10.1146/annurev-economics-081023-024638). DOI 10.1146/annurev-economics-081023-024638.
- Bistline, John E. T., Neil R. Mehrotra, and Catherine Wolfram. "Economic Implications of the Climate Provisions of the Inflation Reduction Act." *Brookings Papers on Economic Activity*, Spring 2023, 77–157. [Brookings](https://brookings.edu/bpea-articles/economic-implications-of-the-climate-provisions-of-the-inflation-reduction-act). Read it as an ex ante model of a law that was later amended (see P.L. 119-21 below).
- U.S. Department of Energy. *Electric Grid Supply Chain Review: Large Power Transformers and High Voltage Direct Current Systems*. Supply Chain Deep Dive Assessment, February 24, 2022. [DOE PDF](https://www.energy.gov/sites/default/files/2022-02/Electric%20Grid%20Supply%20Chain%20Report%20-%20Final.pdf). Its data describe 2019–2021 conditions; record the year of any figure you use.
- International Energy Agency. *Energy Technology Perspectives 2023*. Paris: IEA, January 12, 2023. [IEA report page](https://www.iea.org/reports/energy-technology-perspectives-2023). CC BY 4.0; a free IEA account may be needed to download the PDF. Read the executive summary and the sections "Energy supply chains between transition and disruption" and "Policy priorities to address supply chain risks".

**Required primary sources (time-sensitive; accessed 2026-12-25)**

- Federal Power Act § 201, 16 U.S.C. § 824, "Declaration of policy; application of subchapter." [Office of the Law Revision Counsel, release point 119-120](https://uscode.house.gov/us/usc/119-120/t16/s824/) (current through Public Law 119-120, October 7, 2026). Read subsections (a) and (b)(1). Record the release point you read; the code is updated as laws are enacted.
- *Federal Energy Regulatory Commission v. Electric Power Supply Association*, 577 U.S. 260 (2016), No. 14-840 (consolidated with No. 14-841), decided January 25, 2016. [U.S. Reports on govinfo](https://www.govinfo.gov/app/details/USREPORTS-577/USREPORTS-577-260); [FERC case listing](https://www.ferc.gov/enforcement-legal/legal/court-cases/ferc-v-electric-power-supply-assn-et-al-1). Read the majority opinion's jurisdictional analysis; the compensation question overlaps Y3-02 Problem Set 5.
- Public Law 119-21 (H.R. 1, the FY2025 reconciliation law), enacted July 4, 2025, which terminated many energy-related tax incentives early, including the clean electricity production and investment credits. Read it through Congressional Research Service, *Tax Provisions in P.L. 119-21, the FY2025 Reconciliation Law*, Report R48611, July 29, 2025 ([CRS PDF](https://www.congress.gov/crs_external_products/R/PDF/R48611/R48611.2.pdf)), and record which credit provisions and dates your analysis relies on. Check for later amendments and Treasury guidance before relying on any phase-out date.

**Recommended**

- U.S. Department of Energy. *America's Strategy to Secure the Supply Chain for a Robust Clean Energy Transition*. Report in response to Executive Order 14017, February 24, 2022. [DOE PDF](https://www.energy.gov/sites/default/files/2022-02/America%E2%80%99s%20Strategy%20to%20Secure%20the%20Supply%20Chain%20for%20a%20Robust%20Clean%20Energy%20Transition%20FINAL.docx_0.pdf). Its policy recommendations reflect 2022 federal priorities; use it for the supply-chain framing and data, not as current policy.

**Public records for the docket study**

- FERC [eLibrary](https://elibrary.ferc.gov/) for federal dockets.
- The state commission's own public docket or e-filing system for state cases. Record the docket number, the filing date and access date of every document used, and cite orders by date and page or paragraph. Do not use documents marked confidential, proprietary or CEII, even if a copy is available elsewhere.

## Planned problem sets

None of these is written yet. Each will follow the Y2-04 pattern: analytical problems, a computational problem using an existing lab, a primary-source problem, and worked solutions whose numbers come from code that was run.

**PS1. Federal and state jurisdiction.** Read 16 U.S.C. § 824(a) and (b)(1) and the jurisdictional part of *FERC v. EPSA*, then classify each element of four synthetic programs (a wholesale demand response product, a state-sponsored resource procurement paid through retail rates, a DER aggregation selling into an RTO market, and a distribution interconnection rule) as federal, state or shared, citing the statutory phrase that decides it. For each shared element, state what would have to be true for the other regulator's rule to be preempted. Close with a one-page note on which questions the Court left open and why that matters for Order 2222 implementation studied in Y3-02.

**PS2. How a commission decides a contested case.** Given a synthetic record for a utility investment proposal (party positions, testimony summaries, a proposed settlement and an opposed party's objection), identify the burden of proof, the standard the commission must apply and the findings it must make. Compute the rate impact by customer class under the litigated positions and the settlement using the Y2-03 cost-allocation approach, and test whether the settlement falls within the range of litigated outcomes. The primary-source problem asks the learner to choose the docket for the DOCKET study and map its procedural history from the public record.

**PS3. Resilience screening with network flows.** Extend the network-flow lab to enumerate all single and double arc outages on a synthetic transmission network, compute deliverable capacity and unserved load for each, and attach synthetic event probabilities to obtain EUE. Rank three hardening options (a parallel arc, a capacity upgrade and a local storage resource modeled as a source near load) by EUE reduction per dollar at two VOLL values. Use National Academies (2017) to explain what the screen omits (AC feasibility, restoration time, cross-sector dependence) and why a high-consequence, low-probability event can justify an option that loses on expected value.

**PS4. Supply chains for grid equipment.** Using the 2019 import share, production counts and lead-time ranges reported in DOE (2022), build a stated-input model of large power transformer replacement after correlated failures. Simulate a shared spare pool with standard-library Monte Carlo (pattern of the stochastic adequacy lab) and compute the probability that failures exceed spares and the expected days of reduced transfer capability, as functions of pool size and lead time. Read the IEA (2023) supply-chain sections and identify which concentration risks are about manufacturing capacity and which are about materials, then state what a domestic-content requirement could and could not change in the model.

**PS5. Industrial policy and competitiveness claims.** Write out the externality, learning-spillover and coordination arguments in Juhász, Lane and Rodrik (2024) and the evidence each needs. Solve a two-period learning-by-doing model with a production subsidy to show when the subsidy raises welfare and how incidence splits between producers and buyers under stated elasticities. Then take one result from Bistline, Mehrotra and Wolfram (2023), identify which provisions it relied on that P.L. 119-21 changed, and state, without re-running their model, which direction the change should move the result and what evidence would confirm it. Test one public competitiveness or job-creation claim against official data, recording the source and vintage.

## Required assessments

| ID | Assignment | Planned hours | Assignment link | Solution / status |
|---|---|---:|---|---|
| PS1 | Federal and state jurisdiction | 3 | Not yet published | Not yet published |
| PS2 | How a commission decides a contested case | 4 | Not yet published | Not yet published |
| PS3 | Resilience screening with network flows | 4 | Not yet published | Not yet published |
| PS4 | Supply chains for grid equipment | 4 | Not yet published | Not yet published |
| PS5 | Industrial policy and competitiveness claims | 4 | Not yet published | Not yet published |
| LAB1 | Contingency-enumeration and EUE extension of the [network-flow resilience lab](../../../projects/power-systems/network-flow-resilience/README.md) | 3 | Extension not yet written | Existing lab tests pass; extension tests not yet written |
| LAB2 | Spare-pool Monte Carlo built on the pattern of the [stochastic adequacy lab](../../../projects/power-systems/stochastic-adequacy/README.md) | 2 | Extension not yet written | Existing lab tests pass; extension tests not yet written |
| DOCKET | Docket study of one contested proceeding (2,000–3,000 words) | 4 | Specified below | Rubric below |
| SYN | Concept map and self-assessment | 2 | Specified below | Self-assessed against the [program rubric](../../../ACADEMIC_STANDARDS.md) |
| COURSE | Comparative policy study (Year 3 output) | 10 | Specified below | Rubric below |

Total planned effort: **40 hours** (3 + 4 + 4 + 4 + 4 + 3 + 2 + 4 + 2 + 10). This is a planning estimate built from the assessments above. It is not yet in [progress/course-tracker.csv](../../../progress/course-tracker.csv), which currently lists Year 1 only; add the row when the course moves from Roadmap to Planned, and recalibrate after the first learner pass. Learners who need the Y2-03 remediation above should add its hours separately.

**Course weights (internal self-assessment, not grades):** problem sets 35%; labs 10%; DOCKET 15%; comparative study 35%; concept map and self-assessment 5%.

**Outcome coverage:** outcome 1 in PS1 and COURSE; 2 in PS2 and DOCKET; 3 in DOCKET; 4 in PS3 and LAB1; 5 in PS3, LAB1 and COURSE; 6 in PS4 and LAB2; 7 and 8 in PS5; 9 in COURSE; 10 in PS1, DOCKET and COURSE.

**DOCKET (4 hours of writing; reading time is counted in PS2).** Pick one concluded, contested proceeding before FERC or a state commission, using public filings only: for example a transmission cost-allocation dispute, a resilience or storm-hardening cost recovery case, or a challenge to a state resource procurement. Write a 2,000–3,000 word study that states the question decided, the parties and their positions, the record the decision rests on, the outcome and its date, any rehearing or appeal, and one finding whose record support is weak, with reasons. Build the evidence table from outcome 3 as an appendix. If the proceeding involves a utility the learner works for or with, choose another.

## Computational and empirical work

Both extensions reuse tested, standard-library labs. Their networks, probabilities and costs are synthetic; none represents an actual system, utility or facility.

- **LAB1: resilience screen.** The [network-flow resilience lab](../../../projects/power-systems/network-flow-resilience/README.md) (Edmonds-Karp maximum flow with a minimum-cut certificate; standard library). The extension adds contingency enumeration (all single and double arc removals), unserved load per contingency, probability weighting to EUE, and a cost-effectiveness table for hardening options. Planned tests: with no outage the screen reproduces the lab's 11 MW case result; removing an arc never increases maximum flow; EUE is zero when every contingency leaves deliverable capacity at or above load; the minimum cut of each contingency case certifies its flow. Limitation, from the lab itself: a network-flow model ignores impedance, Kirchhoff's voltage law, voltage and reactive limits, losses and protection, so its deliverable capacity is an upper bound, not a planning result.
- **LAB2: spare-equipment pool.** A new module following the Monte Carlo pattern of the [stochastic adequacy lab](../../../projects/power-systems/stochastic-adequacy/README.md) (repairable two-state availability, seeded simulation; standard library). It simulates failures across a fleet of transformers, draws replacement lead times from a stated range, and tracks spare inventory. Planned tests: with zero failure rate no outage occurs; with spares at least equal to fleet size no failure goes unrecovered beyond the installation time; results are identical for a fixed seed; the simulated mean failure count matches the analytical expectation within its standard error. Inputs taken from DOE (2022) must be labeled with table, year and access date; all other inputs are synthetic and labeled so.

The [Pennsylvania distribution interconnection capstone](../../../projects/policy-analysis/pa-distribution-interconnection-capstone/README.md) is the model for provenance (source hash, access date, transformation notes) and for measurement-first limits on claims; use its pattern for any public dataset in the comparative study. A passing test suite shows that the code computes what it states; it does not establish that a synthetic network's resilience ranking or a stated-input spares model applies to any real system.

## Final project and assessment

**Question.** For one policy problem that two jurisdictions (or two instruments in one jurisdiction) have handled differently, which approach better meets its stated goals, at what cost, for whom, and with what effect on reliability? Examples: two states' approaches to recovering resilience or storm-hardening costs; two approaches to securing grid equipment supply (spare-sharing versus domestic-content incentives); federal versus state procurement routes for a resource class. This is the Year 3 comparative policy study and may reuse the learner's Y3-01 evaluation or Y3-02 accreditation work as one of its inputs.

**Minimum deliverables.**

1. A 4,000–6,000 word study: the policy problem; the institutional setting of each case with its jurisdictional basis (outcome 1) and governing documents cited by version, effective date and access date; the comparison design and why the two cases are comparable; the reliability analysis (from LAB1, LAB2 or the Y3-02 adequacy work); the distributional analysis (who pays and who benefits, by customer class, region or income group as the data allow); results; limitations.
2. A 1,000–1,500 word policy brief for a non-technical decision-maker stating the finding, its uncertainty, the trade-offs and what the evidence cannot establish.
3. A reproducibility package: acquisition scripts with source hashes and access dates, a data dictionary, analysis code with tests, a parameter register separating synthetic and sourced inputs, and every figure and table regenerated from code.

**Limits on claims.** A comparison of two jurisdictions is descriptive unless the design supports a causal reading; state which it is and use causal language only with a defended identification strategy, as in Y3-01. A synthetic resilience or spares model ranks options under stated assumptions; it does not show what a real utility should build. Statements about what a statute or order requires must cite the text; statements about what it will mean in future disputes are opinion and must be labeled so.

**Rubric weights (self-assessment).**

| Criterion | Weight | Meets the standard when |
|---|---:|---|
| Question and comparability | 10% | One policy problem; the two cases are comparable on stated dimensions |
| Institutional and legal accuracy | 20% | Jurisdiction, decision-maker and governing documents correct and cited with version and dates |
| Reliability analysis | 15% | Model, metric and omissions stated; at least two sensitivities; synthetic inputs labeled |
| Distribution and incidence | 15% | Who pays and who benefits, with the grouping and data source stated |
| Evidence and causal discipline | 15% | Descriptive and causal claims separated; alternative explanations addressed |
| Reproducibility | 10% | Clean-clone rerun reproduces every number; tests pass |
| Communication and limits | 15% | Brief is decision-useful; uncertainty, limits and rule-change risk stated |

The work must also meet the [program rubric](../../../ACADEMIC_STANDARDS.md): at least 18/24 with no zero in technical rigor, evidence or reproducibility.

**DOCKET rubric (self-assessment).** Accuracy of the procedural history and citations 30%; evidence table traces each finding to the record 30%; critique of the weak finding is specific and fair 25%; clarity 15%.

## Completion gate

The course is complete only when all of the following exist as the learner's own work:

- PS1–PS5 attempted before their solutions were consulted, then corrected, with corrections kept;
- LAB1 and LAB2 extensions run from a clean clone with tests passing, and at least one result varied and explained;
- the DOCKET study with its evidence table;
- the comparative policy study, policy brief and reproducibility package;
- a concept map linking jurisdiction, regulatory process, resilience, supply chains and industrial policy;
- a self-assessment against the program rubric naming the weakest outcome and the evidence for that judgment;
- actual hours and evidence links recorded in [progress/course-tracker.csv](../../../progress/course-tracker.csv) once the course row exists.

Reading the materials or the solutions does not count as completion.

## Next step

Year 3 ends here. The comparative policy study is the Year 3 output; use it, together with the Y3-01 evaluation and the Y3-02 accreditation study, to test a candidate concentration from the [specialization pathways](../../../curriculum/course-map.md#specialization-pathways) before committing to Year 4. Before advancing, the learner should be able to explain, from their own DOCKET study and comparative study, which parts of their conclusion rest on statute or order text, which on the record of a specific case, and which on a model's assumptions. Return to the [Year 3 guide](../README.md) or the [learning path](../../../curriculum/learning-path.md) for the full route.
