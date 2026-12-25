# Problem Set 8: Survival Analysis, Competing Risks, and Multi-State Models

**Level:** Advanced graduate / doctoral preparation  
**Suggested effort:** 4–6 hours  
**Prerequisites:** Problem Sets 1–3, probability (conditional probability, product limits), maximum likelihood, and Python.  
**Module:** 8 (survival and competing risks)  
**Application:** time from a complete interconnection application to its disposition

**Data discipline:** every dataset in this problem set is synthetic. The 400-application cohort in [`synthetic_cohort.csv`](../../../projects/econometrics/competing-risks-survival/synthetic_cohort.csv) is generated from a stated model with a fixed seed, so the true answers are known. It does not describe any EDC's processing outcomes and must not be presented as if it did.

## Learning objectives

Construct Kaplan-Meier estimates by hand and state their censoring assumption; show why one minus a Kaplan-Meier curve overstates the probability of a cause-specific outcome when other outcomes compete; compute Aalen-Johansen cumulative incidence; distinguish cause-specific hazards from subdistribution (Fine-Gray) hazards and say which question each answers; separate administrative from informative censoring and bound the damage the latter can do; read an interconnection process as a multi-state model; and state what a survival analysis can and cannot claim about causes.

## Setting and notation

An application enters at a time origin (here, the date the application is deemed complete) and is followed in months. It ends in one of \(K\) mutually exclusive causes, here **agreement** (an executed interconnection agreement) or **withdrawal**, or it is still open at the data cutoff and is right-censored. Let \(T\) be the time to disposition, \(J\in\{1,\dots,K\}\) the cause, and \(C\) the censoring time. We observe \(X=\min(T,C)\) and \(\Delta=J\cdot 1\{T\le C\}\), with \(\Delta=0\) for censored records.

- The all-cause survival function is \(S(t)=P(T>t)\).
- The cause-specific hazard is \(\lambda_k(t)=\lim_{h\downarrow0}P(t\le T<t+h,\ J=k\mid T\ge t)/h\).
- The cumulative incidence function (CIF) is \(F_k(t)=P(T\le t,\ J=k)=\int_0^t S(u^-)\lambda_k(u)\,du\).
- The subdistribution hazard is \(\tilde\lambda_k(t)=\lim_{h\downarrow0}P(t\le T<t+h,\ J=k\mid T\ge t\ \text{or}\ (T<t,\ J\ne k))/h\), so that \(F_k(t)=1-\exp(-\int_0^t\tilde\lambda_k)\).

At tied times, treat events as occurring before censoring, so a record censored at month \(t\) is in the risk set at \(t\).

## Problem 1. Kaplan-Meier by hand

Eight synthetic applications (months since complete application, final status):

| Month | 3 | 4 | 4 | 6 | 7 | 9 | 10 | 12 |
|---|---|---|---|---|---|---|---|---|
| Status | withdrawal | agreement | censored | agreement | withdrawal | agreement | censored | agreement |

1. Treat both agreement and withdrawal as "disposition". Build the Kaplan-Meier table: for each distinct time give the risk set \(n_j\), dispositions \(d_j\), records censored, and \(\hat S(t)\).
2. Compute the Greenwood standard error of \(\hat S(3)\) and of \(\hat S(4)\). Explain why the Greenwood interval is unreliable at month 12.
3. What would change in your table if the record censored at month 4 were instead processed before the agreement at month 4? State the convention you used and why it matters for discrete monthly data.
4. State the assumption about censoring under which \(\hat S(t)\) estimates \(P(T>t)\). Give one reason it could fail for interconnection records.

## Problem 2. Why one minus Kaplan-Meier overstates agreement

A common shortcut estimates "the probability of reaching agreement by month \(t\)" as \(1-\hat S_{A}(t)\), where \(\hat S_A\) is a Kaplan-Meier curve that counts only agreements as events and treats withdrawals as censored.

1. Compute \(1-\hat S_A(t)\) at months 4, 6, 9 and 12 for the Problem 1 data.
2. The estimate at month 12 is a probability of one. Explain in words why this cannot be the probability that an application in this cohort reaches agreement.
3. Show algebraically that \(1-\hat S_A(t)\ge \hat F_A(t)\), with equality only when no competing event occurs before \(t\). (Hint: compare the factors \(1-d_{Aj}/n_j\) with the Aalen-Johansen increments in Problem 3.)
4. State the hypothetical quantity that \(1-\hat S_A\) does estimate and the untestable assumption it needs. When, if ever, is that quantity a reasonable policy target?

## Problem 3. Aalen-Johansen cumulative incidence and the two hazards

1. Compute the Aalen-Johansen estimates \(\hat F_A(t)\) and \(\hat F_W(t)\) for agreement and withdrawal at each event time, using \(\hat F_k(t_j)=\hat F_k(t_{j-1})+\hat S(t_{j-1})\,d_{kj}/n_j\). Check that \(\hat F_A+\hat F_W+\hat S=1\) at every time.
2. Compute the Nelson-Aalen cumulative cause-specific hazard of agreement, \(\hat\Lambda_A(t)=\sum_{t_j\le t}d_{Aj}/n_j\), at months 4, 6, 9 and 12. Why is \(1-\exp(-\hat\Lambda_A)\) not the CIF either?
3. In the subdistribution risk set, a record that withdrew stays "at risk" of agreement with weight \(\hat G(t^-)/\hat G(X_i^-)\), where \(\hat G\) is the Kaplan-Meier estimate of the censoring distribution. Compute the weighted risk set at months 4 and 6, and show that the product-limit estimate \(1-\prod(1-d_{Aj}/\tilde n_j)\) reproduces \(\hat F_A\) at those months.
4. In one sentence each, state the question a cause-specific hazard answers and the question a subdistribution hazard answers.

## Problem 4. The synthetic cohort

The cohort has 400 applications that arrive uniformly over a 36-month window; the data are cut at month 36, so applications that arrived late have short follow-up (administrative censoring). Each application starts in a system impact study and either moves to a facilities study or withdraws; from the facilities study it either reaches agreement or withdraws. Large projects (`large_project = 1`) have withdrawal rates 2.5 times those of small projects in both stages; their progression rates are the same. Run

```bash
cd projects/econometrics/competing-risks-survival
python ps8_solutions.py
```

1. Report the final status counts, and the number of applications still at risk at months 6, 12, 24 and 30. What does the last number imply about any estimate beyond month 24?
2. Report \(\hat F_A\), \(\hat F_W\) and \(\hat S\) at months 12 and 24, and the bootstrap 95% interval for \(\hat F_A(24)\).
3. Report \(1-\hat S_A(24)\) and its excess over \(\hat F_A(24)\). Report the "complete-case" share of agreements among applications that have closed. Explain why each is a different, wrong answer to "what share of applications reach agreement within two years".
4. Report the restricted mean time undisposed over the first 24 months and interpret it in one sentence. Why is a restricted mean preferable to a mean or median here?
5. Compare \(\hat F_A(12)\) for applications that entered before month 18 and those that entered at month 18 or later. What would a large difference suggest about the time origin or about calendar-time changes, and why does it matter for pooling cohorts?
6. Report \(\hat F_A(24)\) and its bootstrap interval separately for small and large projects and compare with the analytic values printed under `benchmarks.analytic_h24`.

## Problem 5. Cause-specific versus subdistribution hazard ratios

The script fits a one-covariate proportional hazards model for `large_project` in two ways for each cause: the cause-specific Cox model (competing events leave the risk set) and the Fine-Gray subdistribution model (competing events stay in a weighted risk set).

1. Report the four hazard ratios and the cause-specific 95% intervals.
2. The cause-specific hazard ratio for agreement is close to one, yet large projects reach agreement much less often. Reconcile the two facts using the definition of \(F_k\) in terms of all cause-specific hazards.
3. The subdistribution hazard ratio for agreement is well below one. Explain why it is not evidence that large projects are processed more slowly.
4. A regulator asks two questions: (a) "Do large projects progress more slowly once in the queue?" and (b) "What share of large projects should we expect to reach agreement within two years?" Say which model answers each, and why reporting only one of them misleads.
5. The code prints a model-based standard error for the cause-specific fits only. Why is the same formula not valid for the Fine-Gray fit, and what would you use instead?
6. Compare with the 40,000-application benchmark printed under `benchmarks.n40000_h24`. Is the agreement cause-specific hazard ratio exactly one in the data-generating process? (Think about which stage the undisposed applications are in.)

## Problem 6. Administrative versus informative censoring

1. Define administrative censoring and explain why the data cutoff in Problem 4 is administrative and independent of outcomes in this synthetic design.
2. Give two mechanisms by which censoring in real interconnection records could be informative (related to the outcome), and the direction of bias each would produce in \(\hat F_A\).
3. The script runs a separate simulation, `simulate_informative_censoring`, where half of applications are "hard" (slow to agree, quick to withdraw) and are also censored more often, for example because their records stop being updated while on hold. Report the true agreement CIF at 24 months, the Aalen-Johansen estimate under informative censoring, and the estimate when both types share the same censoring rate. Explain the sign of the bias.
4. Report the worst-case bounds on \(\hat F_A(24)\) for the Problem 4 cohort (every censored record relabeled as a withdrawal, or as an agreement, at its censoring time). Explain what these bounds assume and why they are wide.
5. Propose two diagnostics and one sensitivity analysis you would pre-register for informative censoring with real application data.

## Problem 7. A multi-state view

States: study (start), facilities study, agreement (absorbing), withdrawn (absorbing). Allowed transitions: study to facilities, study to withdrawn, facilities to agreement, facilities to withdrawn.

Six synthetic histories (months):

| Application | Path | Last follow-up |
|---|---|---|
| A | facilities at 2, agreement at 6 | 6 |
| B | withdrawn at 3 | 3 |
| C | facilities at 4 | 8 (censored in facilities) |
| D | facilities at 5, withdrawn at 7 | 7 |
| E | none | 6 (censored in study) |
| F | facilities at 1, agreement at 9 | 9 |

1. Compute the Aalen-Johansen state occupation probabilities \(\hat P_s(t)\) at each transition time, using \(\hat P(t)=\hat P(t^-)(I+d\hat A(t))\) with \(d\hat A_{hj}(t)=d_{hj}(t)/n_h(t)\). Give the risk sets \(n_{\text{study}}(t)\) and \(n_{\text{facilities}}(t)\).
2. Why does \(\hat P_{\text{facilities}}\) drop to zero at month 9? What does that say about the right tail of small-sample occupation curves?
3. For the 400-application cohort, report the occupation probabilities at months 12 and 24 and compare \(\hat P_{\text{agreement}}(24)\) with the competing-risks \(\hat F_A(24)\) from Problem 4. Why are they close but not identical?
4. Report the transition-specific cause-specific hazard ratios for large projects and compare with the data-generating values. Which of Problem 5's puzzles does the multi-state view resolve?
5. State the Markov assumption. Give one interconnection mechanism that would violate it, and say how a clock-reset (semi-Markov) analysis of the facilities stage differs from the clock-forward analysis.

## Problem 8. Design memo: causal limits of time-to-disposition analysis

Write an 800–1,200 word memo, using the [pre-analysis plan template](pre-analysis-plan-template.md) sections 5, 8 and 10 as the structure, on this proposal: "Compare the cumulative incidence of agreement within 18 months before and after a 2026 interconnection rule change at an EDC, and attribute the difference to the rule."

The memo must:

- define the estimand as a contrast of potential cumulative incidence functions, with a fixed horizon and a time origin that the rule cannot move;
- explain why a before/after difference in Aalen-Johansen curves is descriptive unless the cohorts are exchangeable, and name the specific threats (project mix, queue backlog, concurrent policies, changes in what counts as "complete", anticipation by applicants);
- say whether the target is a total effect on agreement (which includes the rule's effect on withdrawal) or a direct effect, and why the second needs much stronger assumptions;
- explain why conditioning on "applications that reached facilities study" is post-treatment selection;
- state the censoring assumption, how the data cutoff differs between pre- and post-rule cohorts, and the sensitivity analysis you would run;
- propose a comparison design (for example, an unaffected size class or EDC as a difference-in-differences contrast of CIFs) and the assumption it needs;
- end with the conditions under which you would report only descriptive results.

## Submission standard

State the estimand (cumulative incidence, cause-specific hazard, subdistribution hazard, state occupation or restricted mean) before reporting any estimate, and name the censoring assumption it relies on. Every number must come from code you ran. A hazard ratio without a statement of which hazard it is earns no credit.

## Readings

- H. Putter, M. Fiocco, and R. B. Geskus, "Tutorial in Biostatistics: Competing Risks and Multi-State Models," *Statistics in Medicine*, 26(11), 2389–2430 (2007). [DOI](https://doi.org/10.1002/sim.2712). Required: data preparation, cumulative incidence, and multi-state models.
- Peter C. Austin, Douglas S. Lee, and Jason P. Fine, "Introduction to the Analysis of Survival Data in the Presence of Competing Risks," *Circulation*, 133(6), 601–609 (2016). [DOI](https://doi.org/10.1161/CIRCULATIONAHA.115.017719). Required: cause-specific versus subdistribution hazards and when to use each.
- Per Kragh Andersen, Ronald B. Geskus, Theo de Witte, and Hein Putter, "Competing Risks in Epidemiology: Possibilities and Pitfalls," *International Journal of Epidemiology*, 41(3), 861–870 (2012). [DOI](https://doi.org/10.1093/ije/dyr213). Required: interpretation pitfalls, including one minus Kaplan-Meier.
- Jason P. Fine and Robert J. Gray, "A Proportional Hazards Model for the Subdistribution of a Competing Risk," *Journal of the American Statistical Association*, 94(446), 496–509 (1999). [DOI](https://doi.org/10.1080/01621459.1999.10474144). Optional: the original subdistribution model.
- Ronald B. Geskus, "Cause-Specific Cumulative Incidence Estimation and the Fine and Gray Model Under Both Left Truncation and Right Censoring," *Biometrics*, 67(1), 39–49 (2011). [DOI](https://doi.org/10.1111/j.1541-0420.2010.01420.x). Optional: the weighting argument behind Problem 3.3 and delayed entry.

**Computational companion:** [competing-risks survival lab](../../../projects/econometrics/competing-risks-survival/README.md), modules `survival.py` and `event_history.py`, and the solution script `ps8_solutions.py`.
