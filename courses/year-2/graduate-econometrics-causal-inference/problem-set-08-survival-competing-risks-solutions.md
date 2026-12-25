# Problem Set 8: Worked Solutions and Instructor Notes

Every number below is printed by `python ps8_solutions.py` in the [competing-risks survival lab](../../../projects/econometrics/competing-risks-survival/README.md) and checked by `test_event_history.py`. Hand calculations are shown so they can be compared with the script. All data are synthetic; nothing here describes any EDC's processing outcomes.

## Problem 1. Kaplan-Meier by hand

1. All-cause Kaplan-Meier table (events before censoring at ties):

| Month | At risk \(n_j\) | Dispositions \(d_j\) | Censored | \(\hat S(t)\) | Greenwood SE |
|---:|---:|---:|---:|---:|---:|
| 3 | 8 | 1 | 0 | 7/8 = 0.875 | 0.1169 |
| 4 | 7 | 1 | 1 | 0.875 × 6/7 = 0.75 | 0.1531 |
| 6 | 5 | 1 | 0 | 0.75 × 4/5 = 0.60 | 0.1817 |
| 7 | 4 | 1 | 0 | 0.60 × 3/4 = 0.45 | 0.1882 |
| 9 | 3 | 1 | 0 | 0.45 × 2/3 = 0.30 | 0.1754 |
| 10 | 2 | 0 | 1 | 0.30 | 0.1754 |
| 12 | 1 | 1 | 0 | 0 | 0 |

2. Greenwood: \(\widehat{\operatorname{Var}}\hat S(t)=\hat S(t)^2\sum_{t_j\le t}d_j/[n_j(n_j-d_j)]\). At month 3, \(0.875\sqrt{1/(8\cdot7)}=0.1169\). At month 4, \(0.75\sqrt{1/56+1/42}=0.1531\). At month 12 the risk set is one record and \(\hat S\) hits zero, so the formula returns zero variance: the interval collapses exactly where information is thinnest. Report the number at risk beside every curve and do not interpret the tail.
3. If the month-4 censoring were processed first, the risk set at month 4 would be 6, not 7, and \(\hat S(4)=0.875\times5/6=0.7292\) instead of 0.75. With monthly data, ties are common; the usual convention (a record censored at \(t\) was still at risk at \(t\)) must be stated, applied to every estimator, and matched to how the source system records "open as of" dates.
4. \(\hat S\) estimates \(P(T>t)\) if censoring is independent of the disposition time (conditionally on any covariates used for stratification) and if every record has a positive chance of being followed to \(t\). It fails if, for example, applications put on hold stop being updated and are later recorded as open at the cutoff, so that censored records are systematically the slow ones.

## Problem 2. Why one minus Kaplan-Meier overstates agreement

1. Counting only agreements as events: month 4, \(1-6/7=0.1429\); month 6, \(1-(6/7)(4/5)=0.3143\); month 9, \(1-(6/7)(4/5)(2/3)=0.5429\); month 12, \(1.0\).
2. Two of the eight applications withdrew. Whatever happens later, they never reach agreement, so the share reaching agreement can be at most 6/8. The shortcut treats a withdrawal as if the application would otherwise have continued and might have reached agreement; the final agreement among one remaining record then pushes the curve to one.
3. Telescoping the product gives \(1-\hat S_A(t)=\sum_{t_j\le t}\hat S_A(t_{j-1})\,d_{Aj}/n_j\), while the Aalen-Johansen estimator is \(\hat F_A(t)=\sum_{t_j\le t}\hat S(t_{j-1})\,d_{Aj}/n_j\), with the same risk sets. The all-cause \(\hat S\) multiplies in the extra factors \(1-d_{Wj}/n_j\le1\), so \(\hat S(t_{j-1})\le\hat S_A(t_{j-1})\) term by term, with equality only if no withdrawal has occurred before \(t_j\). Hence \(1-\hat S_A\ge\hat F_A\).
4. \(1-\hat S_A\) estimates the net (marginal) risk of agreement in a hypothetical world where withdrawal is removed and nothing else changes, which requires the latent agreement time to be independent of the latent withdrawal time. That assumption cannot be tested from competing-risks data. The hypothetical is rarely a sensible policy target for interconnection, because withdrawal is a real outcome that the policy itself may change; it might be relevant only for a question such as "how long would review take if applicants never withdrew," and even then only under the untestable independence assumption.

## Problem 3. Aalen-Johansen cumulative incidence and the two hazards

1. Aalen-Johansen increments use the all-cause \(\hat S\) just before each time:

| Month | \(n_j\) | Event | \(\hat F_A\) | \(\hat F_W\) | \(\hat S\) |
|---:|---:|---|---:|---:|---:|
| 3 | 8 | withdrawal | 0 | 1 × 1/8 = 0.125 | 0.875 |
| 4 | 7 | agreement | 0.875 × 1/7 = 0.125 | 0.125 | 0.75 |
| 6 | 5 | agreement | 0.125 + 0.75/5 = 0.275 | 0.125 | 0.60 |
| 7 | 4 | withdrawal | 0.275 | 0.125 + 0.60/4 = 0.275 | 0.45 |
| 9 | 3 | agreement | 0.275 + 0.45/3 = 0.425 | 0.275 | 0.30 |
| 12 | 1 | agreement | 0.425 + 0.30 = 0.725 | 0.275 | 0 |

   The rows sum to one at every time (for example \(0.425+0.275+0.30=1\) at month 9). At month 12 the estimate of agreement is 0.725, against 1.0 from the shortcut.
2. \(\hat\Lambda_A\) is 0.1429 at month 4, 0.3429 at month 6, 0.6762 at month 9 and 1.6762 at month 12. \(1-\exp(-\hat\Lambda_A)\) is the continuous-time analogue of \(1-\hat S_A\): it transforms one cause-specific hazard as if that cause were the only way out, so it estimates the same hypothetical net risk, not the CIF. The CIF needs all cause-specific hazards, \(F_A(t)=\int_0^t S(u^-)\,d\Lambda_A(u)\) with \(S\) depending on \(\Lambda_W\) too.
3. The censoring distribution has steps at the censored records: at month 4 the censoring risk set (after the agreement) is 6, so \(\hat G(4)=5/6\); at month 10 it is 2, so \(\hat G(10)=1/2\).
   - Month 4: records with \(X\ge4\) number 7, and the month-3 withdrawal stays with weight \(\hat G(4^-)/\hat G(3^-)=1\). Weighted risk set 8, and \(1-(1-1/8)=0.125=\hat F_A(4)\).
   - Month 6: records with \(X\ge6\) number 5; the month-3 withdrawal has weight \(\hat G(6^-)/\hat G(3^-)=5/6\). Weighted risk set \(5.8333\), and \(1-(7/8)(1-1/5.8333)=0.275=\hat F_A(6)\).
   - The script also gives 4.8333 at month 9 and 1.9167 at month 12, reproducing 0.425 and 0.725. Geskus (2011) shows this equivalence in general; the lab tests it on a 600-record simulated cohort to ten decimal places.
4. A cause-specific hazard answers "among applications still open at \(t\), how fast do they reach this outcome?" It describes the mechanism acting on the open pool. A subdistribution hazard answers "how does a covariate shift the probability of ever reaching this outcome by \(t\)?" It is built to model the CIF and mixes the effects on all causes.

## Problem 4. The synthetic cohort

1. Final status: 141 agreements, 144 withdrawals, 115 censored, among 400 applications (156 large). At risk: 231 at month 6, 112 at month 12, 20 at month 24 and 4 at month 30. Beyond month 24 the curves rest on a handful of records that all arrived in the first year of the window; report them, if at all, with the risk set and no interpretation.
2. Month 12: \(\hat F_A=0.2806\), \(\hat F_W=0.3357\), \(\hat S=0.3836\). Month 24: \(\hat F_A=0.4503\), \(\hat F_W=0.4307\), \(\hat S=0.1191\) (the three sum to one up to rounding). Percentile bootstrap 95% interval for \(\hat F_A(24)\): [0.3948, 0.5042] (500 resamples of applications).
3. \(1-\hat S_A(24)=0.7075\), which exceeds \(\hat F_A(24)\) by 0.2572. The complete-case share is 141 of 285 closed applications, 0.4947. The first answers a counterfactual question about a world without withdrawal. The second has no time horizon and conditions on having closed, which over-represents applications that close fast and, with staggered entry, early arrivals; it coincides roughly with \(\hat F_A(24)\) here only by accident of this design. The defensible answer to the question is \(\hat F_A(24)=0.4503\) with its interval.
4. Restricted mean time undisposed to month 24: 10.64 months. On average an application spends 10.64 of its first 24 months without a disposition. The ordinary mean is not identified because 11.9% are still open at month 24 and later follow-up is thin; the restricted mean is identified up to the horizon, has a direct "months of waiting" interpretation, and contrasts of it between groups are additive.
5. \(\hat F_A(12)=0.2864\) for the 220 applications that entered before month 18 and 0.2805 for the 180 that entered at month 18 or later. The two are close, consistent with the stable process the simulation assumes. In real data, a large gap would point to a change in how fast applications move over calendar time (backlog, staffing, rule changes) or in what the time origin means (for example, a changed definition of "complete"). Pooling cohorts assumes the CIF depends on time since origin only; that assumption should be checked, and calendar-period strata used if it fails.
6. Small projects: \(\hat F_A(24)=0.5101\) against an analytic 0.5524. Large projects: 0.3451 against 0.3744. Both estimates fall 0.03 to 0.04 below the analytic values, but each analytic value lies inside its group's bootstrap 95% interval ([0.4382, 0.5836] for small projects, [0.267, 0.4357] for large), so the gaps are sampling error in subgroups with few records at risk near month 24. The 40,000-application run gives 0.4856 for the pooled CIF against the analytic 0.4812, so the estimator is not biased in this design.

## Problem 5. Cause-specific versus subdistribution hazard ratios

1. Large versus small projects:

| Cause | Cause-specific HR (95% CI) | Subdistribution HR | Events |
|---|---|---:|---:|
| Agreement | 1.025 (0.711, 1.478) | 0.623 | 141 |
| Withdrawal | 2.547 (1.829, 3.547) | 2.34 | 144 |

2. \(F_A(t)=\int_0^tS(u^-)\lambda_A(u)\,du\) and \(S\) falls faster when \(\lambda_W\) is larger. Large projects withdraw at 2.5 times the rate, so fewer of them stay open long enough to reach agreement, even though those still open reach agreement at about the same rate.
3. The subdistribution hazard keeps withdrawn applications in its risk set, so a cause that removes applications without agreement lowers the subdistribution hazard of agreement. Its ratio of 0.623 summarizes the lower probability of agreement; it says nothing on its own about processing speed.
4. Question (a) is answered by the cause-specific hazard of agreement, ideally the transition-specific hazard from facilities study to agreement (Problem 7). Question (b) is answered by the CIF, estimated by group with Aalen-Johansen or modeled through a Fine-Gray regression. Reporting only the cause-specific result would suggest size does not matter for outcomes; reporting only the subdistribution result would suggest large projects are processed more slowly. Report both hazards for every cause and the CIFs (Austin, Lee and Fine 2016; Andersen et al. 2012).
5. The Fine-Gray estimating equation uses an estimated censoring distribution \(\hat G\) and keeps records in risk sets after their competing event, so it is not a standard partial likelihood; the inverse of its information matrix ignores both features. Use the robust sandwich variance given by Fine and Gray (1999), or bootstrap by resampling applications (and re-estimating \(\hat G\) in each resample).
6. No. The agreement hazard among open applications is \(b\) times the share of them in the facilities stage, and that share differs by group because large projects withdraw from the study stage faster. The script's analytic ratio is 1.007 at month 1, 1.026 at month 6, 1.035 at month 12 and 1.037 at month 24: close to one but neither exactly one nor constant, so the proportional hazards model is a summary, not the true model. The 40,000-application estimate, 0.999 with a log-scale standard error of 0.0182, sits about one standard error below these values. The subdistribution ratios there are 0.63 (agreement) and 2.38 (withdrawal), matching the 400-application estimates.

## Problem 6. Administrative versus informative censoring

1. Administrative censoring happens because the study ends, not because of anything about the application. Here every application is followed from its entry month to month 36; since entry is uniform and independent of project type and outcomes, the censoring time is independent of the disposition time.
2. (a) Applications on hold or awaiting upgrades stop generating status updates and are dropped or recorded as open: censored records are the slow, withdrawal-prone ones, and \(\hat F_A\) is biased upward. (b) Agreements executed but entered into the tracking system with a lag look open at the cutoff: censored records are disproportionately agreements, and \(\hat F_A\) is biased downward near the cutoff.
3. True agreement CIF at month 24: 0.5676. Aalen-Johansen with informative censoring: 0.6127, an overstatement of 0.0451. With equal censoring rates for both types: 0.5645 against the same truth of 0.5676. Hard applications are censored more, so the risk sets at later times contain too many easy applications, whose high agreement hazard is then applied to everyone still open.
4. Worst-case bounds at month 24: [0.3375, 0.595], around the point estimate 0.4503. They assume nothing about why records are censored: every censored record is set to withdrawal (lower) or agreement (upper) at its censoring time. They are wide because 115 of 400 records are censored, many early. Any narrower interval is bought with an assumption about the censoring mechanism, which must be stated.
5. Diagnostics: compare pre-application covariates (size, technology, review level, feeder) of censored and uncensored records; fit a Cox model for the censoring hazard on those covariates and on the last recorded status; check whether censoring dates cluster at status-system changes or data-extract dates. Sensitivity: inverse-probability-of-censoring weighting with a pre-registered censoring model, plus a tipping-point analysis that raises the post-censoring withdrawal hazard by a factor until the conclusion changes, alongside the worst-case bounds.

## Problem 7. A multi-state view

1. Hand computation (risk sets count records in the state just before \(t\) and still followed):

| Month | Transition | \(n_{\text{study}}\) | \(n_{\text{fac}}\) | \(P_{\text{study}}\) | \(P_{\text{fac}}\) | \(P_{\text{agr}}\) | \(P_{\text{wd}}\) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | F to facilities | 6 | 0 | 0.8333 | 0.1667 | 0 | 0 |
| 2 | A to facilities | 5 | 1 | 0.6667 | 0.3333 | 0 | 0 |
| 3 | B to withdrawn | 4 | 2 | 0.5 | 0.3333 | 0 | 0.1667 |
| 4 | C to facilities | 3 | 2 | 0.3333 | 0.5 | 0 | 0.1667 |
| 5 | D to facilities | 2 | 3 | 0.1667 | 0.6667 | 0 | 0.1667 |
| 6 | A to agreement | 1 | 4 | 0.1667 | 0.5 | 0.1667 | 0.1667 |
| 7 | D to withdrawn | 0 | 3 | 0.1667 | 0.3333 | 0.1667 | 0.3333 |
| 9 | F to agreement | 0 | 1 | 0.1667 | 0 | 0.5 | 0.3333 |

   For example, at month 6 the flow from facilities to agreement is \(0.6667\times1/4=0.1667\). E is censored in study at month 6, so \(P_{\text{study}}\) stays at 0.1667 with no one left to estimate its exits.
2. C was censored at month 8, so at month 9 the facilities risk set is F alone, and F's transition moves the entire remaining facilities mass (0.3333) to agreement. Small-sample occupation curves end in jumps driven by single records; truncate reporting where the risk set falls below a pre-registered minimum.
3. Month 12: study 0.1579, facilities 0.2266, agreement 0.2797, withdrawn 0.3358. Month 24: study 0.0243, facilities 0.096, agreement 0.4476, withdrawn 0.432. The competing-risks \(\hat F_A(24)\) is 0.4503. The multi-state estimator estimates each transition among the records in that state, while the competing-risks estimator pools both transient states into one "open" state; without censoring both equal the empirical proportions, and with censoring they weight records differently. Both are consistent under the Markov and independent-censoring assumptions; in the 40,000-application run both are 0.4856.
4. Transition-specific cause-specific hazard ratios, large versus small:

| Transition | HR | SE of log HR | Events | Data-generating value |
|---|---:|---:|---:|---:|
| Study to facilities | 0.991 | 0.138 | 242 | 1 |
| Study to withdrawn | 2.335 | 0.208 | 95 | 2.5 |
| Facilities to agreement | 1.064 | 0.186 | 141 | 1 |
| Facilities to withdrawn | 2.984 | 0.288 | 49 | 2.5 |

   Each lies within about one standard error of the data-generating value. The multi-state view resolves Problem 5.6: progression is unchanged at both stages, and the agreement hazard ratio in the two-cause model departs from one only because large and small projects are spread differently across stages.
5. Markov assumption: given the current state and time since origin, the future does not depend on how long the application has been in the current state or on its earlier path. Violation: applications that spent a long time in the system impact study are those with complex upgrades, so they also move slowly through the facilities study (duration dependence); a restudy triggered by a higher-queued withdrawal also links stages. A clock-reset (semi-Markov) analysis of the facilities stage measures time since entering facilities, as the lab's `transition_records` does; a clock-forward analysis measures time since application and must enter each record into the facilities risk set only when it arrives there (delayed entry), which this teaching module does not implement.

## Problem 8. Design memo

A strong memo will:

- Define the estimand as \(F_A^{(1)}(18)-F_A^{(0)}(18)\), the difference in potential cumulative incidence of agreement within 18 months of a complete application under the new and old rules, for a stated population of eligible applications. The time origin must be one the rule cannot move; if the rule changes what counts as "complete", use submission date as the origin or treat completeness as an outcome.
- Treat a before/after contrast of Aalen-Johansen curves as descriptive. It identifies the effect only if the pre- and post-rule cohorts are exchangeable, which fails if project mix, queue backlog, staffing, concurrent tariff or market changes, or applicants' anticipation of the rule (rushing or delaying submissions) differ across the boundary.
- Name the target as a total effect on agreement, which includes any effect of the rule on withdrawal. A "direct" effect on review speed holding withdrawal fixed requires cross-world or no-unmeasured-mediator-confounding assumptions that are rarely defensible; the cause-specific hazards can be reported descriptively alongside.
- Reject conditioning on reaching the facilities study: it is affected by the rule, so it is post-treatment selection that can create a difference even if the rule has no effect on agreement.
- State the censoring assumption. Post-rule cohorts have shorter follow-up at any data cutoff, so the 18-month horizon must be fully observed or the comparison restricted to applications with at least 18 months of potential follow-up. Run the Problem 6 sensitivity checks.
- Propose a comparison design, for example a difference-in-differences contrast of 18-month CIFs between a size class or EDC affected by the rule and one that is not, assuming the unaffected group's CIF would have changed by the same amount; check the assumption with several pre-rule cohorts. Cluster inference at the level the rule was assigned and acknowledge few-cluster limits.
- Conclude with explicit conditions for reporting only descriptive results: no credible unaffected comparison group, a changed definition of the time origin, informative censoring that the bounds show could reverse the sign, or too few post-rule applications with full follow-up.

**Grading emphasis:** estimand and time origin (25%), identification and threats (25%), competing events and post-treatment selection (20%), censoring and follow-up (15%), comparison design and inference (10%), communication (5%). A memo that reports a before/after CIF difference as a rule effect without an identification argument does not pass.
