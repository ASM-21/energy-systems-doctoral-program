# Y2-04 Final Project: Market Design Study with a Version-Specific PJM Case

**Stage:** 9 (synthesis)  
**Suggested effort:** 12–16 hours over 4–6 weeks, inside the course's 45–60 hour budget  
**Prerequisites:** Problem Sets 1–8, including the primary-source exercises in Problem 6 of Problem Sets 5, 6 and 7  
**Assessment:** self-assessed against the rubric below and, where possible, reviewed by a reader outside the program. No answer key exists.

The final project is where the course's models meet an actual market rule. The learner picks one PJM rule or design question, documents the rule exactly as it stands in a dated version of the governing document, builds or adapts one of the course's models to analyze it, and writes a research paper or technical memo that separates what the model shows from what the actual market does.

## Choosing a question

Pick one question in one of these areas. Each names the course labs that can serve as a starting point.

| Area | Example question | Starting labs |
|---|---|---|
| Capacity market design | How does the slope of the capacity demand curve change price volatility and the payoff to withholding? | Resource adequacy and capacity markets; market power screens |
| Accreditation | How sensitive are class ELCC values to the reliability metric and to correlated outages? | Resource adequacy and capacity markets; stochastic resource adequacy |
| Scarcity pricing | How does the shape of a reserve demand curve change scarcity revenue and the missing money? | Market-design sequence; energy and reserve co-optimization |
| Transmission | Which benefit metric would change the ranking of two candidate projects in a planning window? | Transmission expansion benefits; three-bus DC-OPF |
| Market power | Does a three-pivotal-supplier test flag the conditions under which withholding is profitable in a constrained zone? | Market power screens; three-bus DC-OPF |
| Model fidelity | How large are the price and dispatch errors of a DC market model in a stressed case, and which corrections remove most of them? | AC feasibility of a DC-OPF dispatch; AC power flow |

A good question is narrow enough to answer in 15 hours, names the quantity that will answer it, and states in advance what result would change the conclusion.

## Required components

1. **Question and scope (1 page).** The question, why it matters for market outcomes, the quantity that will answer it, and what is out of scope.
2. **Version-specific rule summary (2–3 pages).** The PJM tariff, manual and FERC order sections that govern the question, each identified by title, version or revision, effective date, section, and access date. Quote only what is needed and paraphrase the rest. State which parts are in effect, which are pending (compliance filings, rehearing, litigation) and which changed in the last three years.
3. **Literature and prior analysis (1–2 pages).** At least five sources, including the market monitor's most recent report section on the topic and at least two peer-reviewed papers, each verified against the publisher.
4. **Model (2–3 pages plus code).** A formulation in mathematical notation, the code (an extension of a course lab or a new model in the same standards: tests, documented inputs, no undisclosed data), and a register of every parameter with its source or a statement that it is synthetic.
5. **Analysis.** A base case, at least two sensitivity analyses on the parameters that most affect the answer, and one independent check (an analytical special case, a finite difference, or a comparison with a published figure).
6. **Comparison with the actual rule (1–2 pages).** Where the model's design differs from PJM's, which differences matter for the answer, and in which direction.
7. **Limitations and failure conditions (1 page).** The conditions under which the conclusion would fail, and what data or model would be needed to test them.
8. **Reproducibility package.** A README with run instructions, pinned dependencies, tests passing in CI, and every figure and table regenerated from code.

The paper or memo should be 10–15 pages including figures, excluding the code and source register.

## Milestones

| Week | Milestone | Evidence |
|---|---|---|
| 1 | Question and scope approved by the learner's own written check against the "good question" test above | Scope page in the research log |
| 2 | Rule summary and source register complete | Register with versions and access dates |
| 3–4 | Model built, tested, base case run | Code and tests in the repository |
| 5 | Sensitivities and independent check | Results tables and figures |
| 6 | Paper or memo and reproducibility package | Final document; CI passing |

## Rubric

Each criterion is scored 0 (missing), 1 (present but weak) or 2 (meets the standard). A passing project scores at least 12 of 16 with no zeros.

| Criterion | Meets the standard when |
|---|---|
| Question | Narrow, answerable, with a stated quantity and a stated result that would change the conclusion |
| Rule accuracy | Every claim about PJM rules is tied to a dated document and section; pending and in-effect rules are distinguished |
| Literature | Sources are verified, relevant, and used to position the question, not listed |
| Formulation | Objective, constraints and assumptions are explicit; the model's omissions are stated |
| Implementation | Tested code, documented inputs, results reproducible from a clean clone |
| Analysis | Base case, at least two sensitivities on the parameters that matter, one independent check |
| Interpretation | Model output is not presented as a market outcome; the comparison with the actual rule is specific |
| Limitations | Failure conditions are concrete and testable |

## Completion evidence

Record the project in the [course tracker](../../../progress/course-tracker.csv) and the [research log](../../../progress/research-log.md) with links to the document, the code and the source register. The course's completion standard (see the [course guide](README.md#completion-standard)) is met only when the rubric is passed and the reproducibility package runs in CI.
