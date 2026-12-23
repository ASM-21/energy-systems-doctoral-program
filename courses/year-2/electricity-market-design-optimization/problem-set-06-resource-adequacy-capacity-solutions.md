# Solution Notes: Resource Adequacy, Accreditation, and Capacity Mechanisms

All results use the synthetic cases in the problem set. Every number below is reproduced by the [companion lab](../../../projects/energy-economics/resource-adequacy-capacity/README.md) (`python resource_adequacy.py`) and checked by its tests. Problem 6 has no answer key: it depends on the current versions of PJM's documents.

## Problem 1: The capacity outage probability table

**Table.** With p = 0.05 for each 100 MW unit and 0.10 for G3:

| MW on outage | How | Probability |
|---:|---|---:|
| 0 | all up | 0.9025 × 0.9 = 0.81225 |
| 50 | G3 down | 0.9025 × 0.1 = 0.09025 |
| 100 | one 100 MW unit down | 0.095 × 0.9 = 0.08550 |
| 150 | one 100 MW unit and G3 down | 0.095 × 0.1 = 0.00950 |
| 200 | both 100 MW units down | 0.0025 × 0.9 = 0.00225 |
| 250 | all down | 0.0025 × 0.1 = 0.00025 |

The probabilities sum to 1. Available capacity is 250 MW minus the outage.

**Hourly metrics.**

| Load (MW) | States short of load | LOLP | Expected unserved (MWh) |
|---:|---|---:|---:|
| 140 | available 100, 50, 0 | 0.01200 | 40(0.0095) + 90(0.00225) + 140(0.00025) = 0.6175 |
| 180 | available 150 or less | 0.09750 | 3.6625 |
| 210 | available 200 or less | 0.18775 | 7.4900 |
| 240 | available 200 or less | 0.18775 | 13.1225 |

**LOLH = 0.485 hours** and **EUE = 24.8925 MWh** over the four hours.

**Deterministic check.** UCAP = 2 × 100 × 0.95 + 50 × 0.90 = **235 MW**. The hours at 140, 180 and 210 MW pass (load below UCAP), yet their LOLP is 0.012, 0.0975 and 0.188; only 240 MW fails. UCAP is the mean of available capacity. Shortages come from the lower tail of its distribution, and a 100 MW unit outage moves available capacity by 100 MW at once. A mean-based check cannot see the tail.

**Same LOLP, more unserved energy.** At 210 and 240 MW the same outage states cause a shortage (every state with 200 MW or less available), so LOLP is identical. Each shortage is deeper at 240 MW: 40 MW instead of 10 MW in the most likely shortage state. A customer exposed to curtailment cares about unserved energy (how much, and for how long), which LOLP ignores.

**Splitting G3 into two 25 MW units.** LOLP at 140 MW rises from 0.0120 to **0.02055**; expected unserved energy falls from 0.6175 to **0.532 MWh**. With one 100 MW unit out, the original system has 150 MW available unless G3 fails; the split system falls to 125 MW whenever either small unit fails, which is almost twice as likely (0.19 against 0.10). But each such shortage is 15 MW, not 90 MW, and the chance of losing all 50 MW falls to 0.01. Smaller units make shortages more frequent and shallower. Frequency metrics and energy metrics can rank the same two systems in opposite orders.

## Problem 2: Reliability of the synthetic fleet

**Base fleet.** Installed 1,250 MW against a 1,000 MW peak: installed reserve margin **25.0%**. UCAP 1,175.8 MW: UCAP reserve margin **17.6%**. LOLE **0.478 days/year**, LOLH **1.32 hours/year**, EUE **62.1 MWh/year**, which is **12.6 parts per million** of the 4.91 TWh of annual energy.

**LOLE against LOLH.** A day's LOLE contribution is the LOLP at its peak hour, which is at most the sum of its hourly LOLPs, so LOLE ≤ LOLH. It is more than LOLH/24 because shortage risk is concentrated in a few late-afternoon hours of a few summer days: LOLH/LOLE ≈ 2.8, so a typical risky day carries about three hours of risk. LOLE counts days with a shortage; LOLH counts hours.

**Meeting the standard.** **78.0 MW** of perfect capacity brings LOLE to 0.099 days/year, with LOLH **0.251 hours/year** and EUE **10.8 MWh/year** (2.2 ppm). UCAP rises to 1,253.8 MW: a **25.4%** UCAP reserve margin. Meeting the standard takes almost 8 more points of UCAP margin than the base fleet has.

**Why LOLE jumps.** Available capacity takes integer MW values, so P(available < x) is constant between integers and jumps at each one. LOLE evaluates that step function at 365 daily peaks, so it moves in small discrete jumps as capacity is added. EUE integrates the shortfall and is continuous and piecewise linear in added capacity. The lab therefore reports the smallest addition that brings LOLE to 0.1 or below, and uses EUE for ELCC.

**Rare-deep versus frequent-shallow.** EUE (or normalized EUE) separates them; LOLE does not. Storage sizing turns on the difference: a four-hour battery covers frequent shallow evening shortfalls well and long deep ones poorly. So do demand response program design and load-shed planning.

## Problem 3: What a reliability standard is worth

**First-order condition.** EUE(K) = Σₕ E[(Lₕ − K − A)⁺]. Differentiating inside the expectation, dEUE/dK = −Σₕ P(A < Lₕ − K) = −LOLH(K). Total cost CONE·K + VOLL·EUE(K) is convex (its second derivative is VOLL times a sum of densities), so the optimum satisfies

> CONE = VOLL × LOLH(K\*), so LOLH(K\*) = CONE / VOLL.

Add capacity until one more MW-year of capacity costs exactly what it saves: one MW of avoided shortage in each expected shortage hour, valued at VOLL.

**Optimum.** CONE / VOLL = 12 hours/year. The optimum **retires 118.3 MW** of perfect-capacity equivalent: LOLH **12.0 h/yr**, LOLE **3.77 days/year**, EUE **650.5 MWh/year**. Relative to the base fleet, annual cost changes by **−$8.32 million** at the optimum and by **+$8.85 million** at the standard ($9.36 million of capacity, less $0.51 million of avoided outage cost).

**Implied VOLL.** The standard is optimal only if VOLL = CONE / LOLH = 120,000 / 0.251 ≈ **$478,000/MWh**, about 48 times the assumed $10,000/MWh. Published VOLL estimates vary widely by customer class, outage duration and notice, but the learner should find that typical survey-based values sit one or more orders of magnitude below the implied figure. Cite each estimate with its year, method and customer class.

**Why keep a strict standard.** Three defensible reasons:

1. Shortages are not shed in proportion to EUE: rotating outages hit some customers for hours, and critical loads (hospitals, water) have much higher VOLL. This argues for a different **VOLL** or a customer-specific one.
2. The model misses the events that dominate real risk: correlated cold-weather outages, multi-day heat, fuel supply failure. Their LOLH is far larger than the independent-outage model shows. This is a reason to change the **model**, after which the standard may look less strict.
3. Large blackouts have costs that EUE does not scale linearly: cascading, restoration time, public safety, political consequences. This argues for a **metric** that weights deep or long events more than shallow ones, or for explicit risk aversion.

A standard set to protect against model error is a reason to fix the model, not a reason to stop measuring the standard's cost.

**Energy-only benchmark.** A peaker earns (VOLL − mc) in each shortage hour, so it needs 120,000 / (10,000 − 80) = **12.10 shortage hours per year**, which matches the optimum's 12.0 hours (the gap is the peaker's marginal cost, which the perfect-capacity optimum ignores). At the standard, LOLH is 0.251 hours, so scarcity rent is 0.251 × 9,920 ≈ **$2,489/MW-year**. Missing money is 120,000 − 40,000 − 2,489 = **$77,511/MW-year**, 97% of net CONE ($80,000). A capacity payment near net CONE is what it takes to hold capacity at a standard much stricter than VOLL justifies.

## Problem 4: Accreditation

**Lumpy versus small units.** Both options have 141 MW of UCAP. Measured by EUE, one 150 MW unit has an ELCC of **113.7 MW** (81% of UCAP); five 30 MW units have **138.1 MW** (98%). One large outage removes 150 MW at once and lands in the tail where shortages happen; five small units rarely all fail together. Even the small units accredit slightly below UCAP, because risk is convex in available capacity. UCAP accreditation overpays large units relative to the reliability they add.

**Solar tranches (EUE).**

| Tranche | Installed (MW) | Marginal ELCC (MW) | Average ELCC |
|---:|---:|---:|---:|
| 1 | 100 | 29.4 | 29.4% |
| 2 | 200 | 22.7 | 26.0% |
| 3 | 300 | 17.1 | 23.1% |
| 4 | 400 | 12.8 | 20.5% |
| 5 | 500 | 9.5 | 18.3% |

The load peaks at hour 17, when solar output is already falling. Each tranche removes late-afternoon risk and pushes the riskiest hours later, toward and past sunset, where the next tranche produces little. Marginal ELCC falls because solar's own success moves the net peak out of its production window. With an earlier load peak, the first tranche would be worth more and the decline would start later.

**Day-based LOLE as the metric.** Marginal ELCC is 30.3, 24.0, 15.4, 12.4 and 6.9 MW (cumulative 89.0 MW, average 17.8% at 500 MW). It tracks the EUE sequence for the first two tranches, then the decline turns uneven: the steps are 6.3, 8.6, 3.0 and 5.5 MW against a smooth 6.7, 5.5, 4.4 and 3.3 MW under EUE, and the fifth tranche is worth 6.9 MW against 9.5. LOLE looks only at each day's peak net-load hour and moves in integer-MW jumps, so the answer depends on which daily peaks cross a step. An accreditation metric should be smooth and monotone in added capacity, and the same metric should define both the reliability requirement and the accreditation, so that accredited MW add up to the reliability they claim.

**Marginal versus average accreditation.** At the 500 MW tranche's marginal ELCC (9.5%), total solar is accredited at **47.4 MW**; its cumulative ELCC, measured against the base fleet's reliability, is **91.5 MW**. Marginal accreditation pays the solar fleet for 44.1 MW less than the reliability it provides as a whole; unless the requirement is computed on the same accounting, accredited MW and the reliability they represent no longer add up. Marginal accreditation gives the right entry signal: a new plant is paid for what it adds. Average accreditation pays the next solar entrant 18.3% when it adds 9.5%, so it encourages more of the resource whose value is falling. The cost of the marginal rule falls on existing plants whose ELCC has been eroded by later entry of their own kind; those plants gain under the average rule.

**Correlated outages.** If cold weather takes out gas-fired units together, their joint outage probability in winter peak hours is far above the product of their individual forced outage rates. ELCC falls most for the class most exposed to that common cause, often gas peakers and combined cycles without firm fuel, and the system's risk shifts toward winter mornings. UCAP from historical forced outage rates averages over all hours and treats outages as independent, so it misses both the correlation and its timing.

## Problem 5: Capacity demand curves and the auction

**Long run.** Net CONE = 80,000 / 365 = **$219.18/MW-day**. The requirement is 1,175.8 + 78.0 = **1,253.8 MW** UCAP. All existing resources and demand response clear, new entry clears **48.0 MW**, and the price is **$219.18/MW-day**. The entrant is marginal, and the curve passes through (100% of requirement, net CONE), so the market clears exactly at the requirement at the entrant's price. That is the design intent: in long-run equilibrium the curve procures the requirement at the cost of new entry.

**Short run without entry.**

| Case | UCAP offered | Share of requirement | Price ($/MW-day) | Payments ($/year) |
|---|---:|---:|---:|---:|
| No demand response | 1,175.8 | 93.8% | 328.77 (cap, 1.5 × net CONE) | 141.1 million |
| With 30 MW demand response | 1,205.8 | 96.2% | 303.11 | 133.4 million |

Demand response is paid 30 × 303.11 × 365 = $3.3 million, but it lowers the price by $25.66/MW-day on the other 1,175.8 MW, a saving of $11.0 million. Net payments fall **$7.7 million**. In a shortage, the price effect on inframarginal capacity dominates the quantity effect.

**Vertical versus sloped.** A vertical curve at the requirement prices a 50 MW shortfall at the cap and a 50 MW surplus at zero. The sloped curve prices the same deviations at **$306.58** and **$44.37**: still a large swing, but continuous. With a vertical curve, any supplier whose withholding creates a shortfall moves the price from zero or net CONE to the cap, which is the pivotal-supplier logic of Problem Set 5 applied to capacity. The slope gives residual demand some elasticity, lowering both price volatility and the payoff to withholding.

**Two ways to pay missing money.** In this model a peaker needs net CONE either way: as a fixed capacity payment, or as expected scarcity rent from VOLL prices in about 12 shortage hours a year. Real markets break the equivalence: energy offer caps and administrative scarcity prices sit below VOLL; investors value a stable payment more than a volatile one with the same mean (risk aversion and financing cost); the capacity requirement is set to a standard stricter than the VOLL optimum; and capacity products carry performance obligations and penalties that energy prices do not.

**Load forecast error.** The requirement scales with the forecast. In the short-run case with demand response, a forecast 1% too high raises the price to **$323.98** (+6.9%); 1% too low lowers it to **$281.81** (−7.0%). On this curve a 1% forecast error moves the price by about 7%, applied to every cleared MW. The forecast, the reserve-margin study and the accreditation method are as consequential for the price as any offer.

## Problem 6

No answer key. Check that every figure is tied to a dated document and section, and that the comparison separates what the model omits from what the model gets wrong.
