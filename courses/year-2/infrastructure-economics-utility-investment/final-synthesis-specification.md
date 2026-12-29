# Y2-03 Final Synthesis: Investment and Regulatory Memo on a Public Pennsylvania Docket

**Stage:** Module 9 (synthesis)  
**Suggested effort:** 7–10 hours over 3–4 weeks, inside the course's 30–40 hour budget  
**Prerequisites:** Problem Sets 1–6, including the Problem Set 5 case work (source register, institutional map, risk register) and the Problem 6 source register from Problem Set 6  
**Assessment:** self-assessed against the rubric below and, where possible, reviewed by a reader outside the program. No answer key exists.

The synthesis turns the Problem Set 5 case into one decision document. The learner keeps the public Pennsylvania proceeding chosen in Problem Set 5, completes and corrects its source register and risk register, adapts the course's tested model to the parts of the record that support calculation, and writes a memo that a commission staff reader could check line by line. The memo separates what the record establishes, what a party asserts, what the commission found, and what the model assumes.

This is a public-record exercise. Use only documents filed in the public docket, published tariffs, commission orders, annual reports, FERC Form 1 and EIA data. Do not use employer systems, internal work products, customer records or nonpublic planning data, even where the learner has lawful access to them. A synthesis built on the model alone, without the docket, does not meet the standard.

## Choosing the question

Keep the Problem Set 5 proceeding and pick one decision question about it. Each names the course models that can serve as a starting point.

| Area | Example question | Starting models |
|---|---|---|
| Revenue requirement | How much of the requested increase is driven by the proposed investment, and how sensitive is it to the allowed return and depreciation life? | Problem Set 1 revenue requirement; `utility_regulation.py` annuity and NPV functions |
| Class cost allocation | Would the commission's adopted class revenue change materially under the allocator or classification a party proposed instead? | `cost_allocators.py`; Problem Set 6 Problems 1–3 |
| Rate design and bill incidence | Who inside the residential class would see the largest bill changes under the proposed customer charge, and what data would be needed to say whether they are low-income? | `bill_distributions.py`; Problem Set 6 Problem 4 |
| Investment timing | Does the record support building the proposed facility now rather than in two or three years, and what load evidence would change that? | `investment_deferral.py`; Problem Set 4; Problem Set 6 Problem 5 |
| Cost recovery and risk | Under the proposed recovery mechanism, who bears a construction cost overrun or a load forecast that does not materialize? | Problem Set 3 incentive comparison; Problem Set 5 risk register |

A good question can be answered in about 8 hours, names the quantity that will answer it (dollars of class revenue, a bill-change percentile, an expected cost difference between building now and waiting), and states in advance what result would change the recommendation.

## Required components

1. **Question and record (1 page).** The question; the utility, docket number, proceeding title and procedural status on the review date; the test year or planning horizon; and which documents are testimony, settlement, commission order or effective tariff.
2. **Source register (appendix).** The corrected Problem Set 5 register extended with the Problem Set 6 Problem 6 items. For each entry: document title, docket number, party, filing or order date, page, exhibit or paragraph, access date, legal status, and the claim it supports. Every number in the memo that comes from the record is traceable to one entry.
3. **Institutional map (1 page).** The Problem Set 5 decision-rights map, corrected for any errors found since, limited to the decisions the question touches.
4. **Model (2–3 pages plus code).** The calculation in notation, the code (an extension of the course lab or a new script in the same standards: tests, documented inputs, no undisclosed data), and a parameter register that marks every input as record-sourced (with its source register entry), derived (with the calculation), or synthetic or assumed (with the reason). Where the record does not disclose an input, use a bounded or symbolic calculation and say so, as Problem Set 5 requires; do not manufacture a figure and present it as the utility's.
5. **Analysis.** A base case tied to the record, at least two sensitivity analyses on the inputs that most affect the answer, and one independent check (a hand calculation of one figure, a reconciliation to a total in the filing, or an analytical special case such as zero uncertainty in a deferral model).
6. **Risk register (appendix).** The Problem Set 5 register updated with what the model now shows: for each risk, who is best placed to manage it, who bears it under the proposed mechanism, the size of the effect where the model can estimate it, and the evidence gap.
7. **Recommendation and counterargument (1–2 pages).** Approve, modify, defer, reject, or "the record does not support a recommendation", with the strongest counterargument and the result that would reverse it.
8. **Limitations (1 page).** Separate known facts, party assertions, commission findings, model assumptions and unknowns, and state the conditions under which the conclusion would fail.
9. **Reproducibility package.** A README with run instructions, tests passing, and every table regenerated from code. Synthetic or assumed inputs are labeled wherever they appear.

The memo is 2,000–3,000 words, excluding the registers, code and tables, written for a commission staff or senior policy reader. This is the course's completion memo; it replaces, not adds to, the Problem Set 5 investment memo, which becomes its first draft.

## Milestones

| Week | Milestone | Evidence |
|---|---|---|
| 1 | Question chosen and checked against the "good question" test; procedural status confirmed on a stated date | Question page in the research log |
| 1–2 | Source register and institutional map corrected and extended | Register with statuses and access dates |
| 2–3 | Model adapted, tested, base case and sensitivities run | Code, tests and result tables |
| 3–4 | Risk register updated; memo, recommendation and limitations written | Final memo and appendices |

## Rubric

Each criterion is scored 0 (missing), 1 (present but weak) or 2 (meets the standard). A passing synthesis scores at least 12 of 16 with no zeros.

| Criterion | Meets the standard when |
|---|---|
| Question | Narrow, answerable, tied to the docket, with a stated quantity and a stated result that would change the recommendation |
| Record accuracy | Procedural status is correct on a stated date; proposals, settlements, findings and effective tariffs are distinguished; every record figure traces to the source register |
| Institutions | Decision rights are assigned by statute, regulation, tariff or order, not by participation in a process |
| Model | Notation, inputs and omissions are explicit; record, derived and synthetic inputs are labeled; missing inputs are bounded rather than invented |
| Analysis | Base case, at least two sensitivities on the inputs that matter, and one independent check |
| Incidence and risk | Shows who pays, who benefits and who bears downside risk, and does not present a class average as a customer-level result or a transfer as a societal benefit |
| Recommendation | Follows from the evidence, names the strongest counterargument, and does not present a policy preference as a record finding |
| Reproducibility and limitations | Results regenerate from a clean copy; failure conditions are concrete and testable |

## Completion evidence

Record the synthesis in the [course tracker](../../../progress/course-tracker.csv) and the [research log](../../../progress/research-log.md) with links to the memo, the code and the registers. The course's completion gate (see the [course guide](README.md#completion-gate)) is met only when the rubric is passed, all required problem sets have been attempted and corrected, and the model runs from a clean copy. Until a learner produces that evidence, this specification describes planned work, not completed work.
