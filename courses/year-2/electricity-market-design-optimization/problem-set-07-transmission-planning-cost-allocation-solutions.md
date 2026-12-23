# Solution Notes: Transmission Planning, Benefits, and Cost Allocation

All results use the synthetic two-zone case. Every number below is reproduced by the [companion lab](../../../projects/power-systems/transmission-expansion-benefits/README.md) (`python transmission_planning.py`) and checked by its tests. Dollar figures are per year unless marked per hour. Problem 6 has no answer key.

## Problem 1: One block by hand (Peak)

**300 MW tie.** West has 720 MW of cheap supply (wind 220 at $0, coal 500 at $25) against 300 MW of load, so it wants to export 420 MW but can send only 300. West serves 600 MW: wind 220, coal 380, price **$25**. East serves 1,650 − 300 = 1,350 MW: CC 900, steam 400, CT 50, price **$90**. Production cost = 380(25) + 900(40) + 400(55) + 50(90) = **$72,000/hour**.

**600 MW tie.** Clearing 1,950 MW as one market: wind 220, coal 500, CC 900, steam 330, price **$55** in both zones. West generation is 720 MW, so the flow is 420 MW, below the 600 MW limit: the tie does not bind. Production cost = 500(25) + 900(40) + 330(55) = **$66,650/hour**.

**Settlement per hour.**

| | 300 MW tie | 600 MW tie | Change |
|---|---:|---:|---:|
| West load payments | 300 × 25 = 7,500 | 300 × 55 = 16,500 | +9,000 |
| East load payments | 1,650 × 90 = 148,500 | 1,650 × 55 = 90,750 | −57,750 |
| West generator rents | 220 × 25 + 380 × 0 = 5,500 | 220 × 55 + 500 × 30 = 27,100 | +21,600 |
| East generator rents | 900 × 50 + 400 × 35 = 59,000 | 900 × 15 = 13,500 | −45,500 |
| Congestion rent | 300 × (90 − 25) = 19,500 | 0 | −19,500 |

With the 300 MW tie, load pays 156,000; generators are paid 600 × 25 + 1,350 × 90 = 136,500; the difference is the 19,500 congestion rent.

**Identity.** Production cost falls by 72,000 − 66,650 = **$5,350/hour**. The parts: load surplus +57,750 − 9,000 = +48,750; generator rents +21,600 − 45,500 = −23,900; congestion rent −19,500. Sum: 48,750 − 23,900 − 19,500 = **5,350**.

**West load.** The upgrade lets West sell its cheap power into the East price, so West's price rises from $25 to $55 and West load pays more. West's wind and coal owners gain.

## Problem 2: Annual benefits and who gets them

**Totals.** Production cost falls from **$359.2 million** to **$317.5 million**. With the 300 MW tie, East is 50 MW short for the 12 stress hours (600 MWh unserved, $6.0 million of outage cost at VOLL); with the 600 MW tie, West can export 400 MW in those hours and nothing is unserved. Societal benefit = $41.7 million production cost savings + $6.0 million avoided outage = **$47.7 million**.

**By party.**

| | West | East | Total |
|---|---:|---:|---:|
| Load-payment savings | −27.3 | +197.9 | +170.5 |
| Generator rent change | +77.5 | −153.7 | −76.1 |
| Congestion rent change | | | −52.7 |
| Avoided outage cost (load) | | +6.0 | +6.0 |
| **Sum** | | | **+47.7** |

($ million/year.) East load's saving, $197.9 million, is about four times the societal benefit. Almost all of it is a transfer from East generators ($153.7 million) and from the congestion rent ($52.7 million). Transmission is mainly a redistribution device with a modest efficiency gain on top.

**Congestion rent.** It falls from **$85.2 million** to **$32.5 million**; after the upgrade only the off-peak block (3,610 hours) is still congested. If all congestion rent had been returned to East load through rights, East load's net gain would be 197.9 − 52.7 = **$145.1 million**: the upgrade replaces a rebate East load was already receiving.

**Stress hours.** In the 12 stress hours East is short, so its price is the $2,000 shortage price on 1,900 MW of served load ($45.6 million); after the upgrade it is $90 on 1,950 MW ($2.1 million). That **$43.5 million**, 22% of East's load savings, comes from 0.14% of the year. Load-payment benefits scale with the shortage price, which is an administrative parameter. A beneficiary calculation based on load payments inherits that sensitivity; the societal benefit, which values unserved energy at VOLL and does not depend on the shortage price, does not.

**Generator funding.** West generators gain $77.5 million, more than twice the $35 million revenue requirement, so they could pay. But making generators fund network upgrades charges them for benefits that also flow to East load, discourages entry where the network is cheap to expand, and creates a free-rider problem: the first generator to pay for an upgrade gives capacity to later entrants who did not. It also confuses participant funding of interconnection facilities with funding of shared network upgrades.

## Problem 3: Is it worth building?

**Ratios.** Base: 47.7 / 35 = **1.36**.

| Scenario | Societal benefit ($ million) | Benefit-cost ratio |
|---|---:|---:|
| Base | 47.7 | 1.36 |
| Low gas | 18.3 | 0.52 |
| High gas | 86.8 | 2.48 |
| Wind growth | 63.3 | 1.81 |
| Load growth | 57.9 | 1.66 |

**Weighted.** Expected benefit = 0.40(47.7) + 0.15(18.3 + 86.8 + 63.3 + 57.9) = **$53.0 million**, a ratio of **1.52**. In the low-gas world the line costs $35 million and returns $18.3 million: a **$16.7 million per year** regret. A positive expected value does not rule out a bad outcome in the scenario where gas is cheap.

**Why gas and wind raise the value.** The line substitutes West coal and wind for East gas. The price gap it closes is set by East gas costs, so higher gas prices widen the gap and raise the production cost savings. More wind adds more zero-cost energy that the old tie cannot deliver: with the 300 MW tie extra wind displaces West coal; with the 600 MW tie it displaces East steam and CC. East's load-payment savings do not change in the wind-growth scenario because the marginal units, and therefore every block's prices, are the same in both cases: more wind changes what runs below the margin, not what sets the price.

**450 MW against 600 MW.**

| Option | Cost ($ million) | Base benefit | Base ratio | Weighted benefit | Weighted ratio |
|---|---:|---:|---:|---:|---:|
| 450 MW | 20 | 33.0 | 1.65 | 37.1 | 1.86 |
| 600 MW | 35 | 47.7 | 1.36 | 53.0 | 1.52 |
| Increment 450 → 600 | 15 | 14.7 | **0.98** | 15.9 | **1.06** |

In the base case the 450 MW option has the larger net benefit ($13.0 million against $12.7 million). With scenario weights the 600 MW option is slightly ahead ($18.0 million against $17.1 million), but the last 150 MW returns only $1.06 per dollar. Both projects pass a total-ratio screen; only the incremental test shows that most of the larger project's value is already in the smaller one. Unless building 600 MW later is much more expensive than building it now, the 450 MW option is the better recommendation, and it passes a 1.25 threshold in every scenario but low gas.

**Thresholds above 1.** Benefits are forecasts with optimism bias and omitted downside risk, and costs tend to overrun; a margin above 1 protects ratepayers against both. The cost: a threshold rejects projects whose expected net benefit is positive, which matters most for projects with large benefits that the model does not count (reliability, resilience, option value).

## Problem 4: Who pays?

**Charges** ($ million/year).

| Rule | West | East |
|---|---:|---:|
| Load-ratio share (17.1% / 82.9% of energy) | 5.98 | 29.02 |
| Beneficiary pays (load savings) | 0 | 35.00 |
| Flow based | 0 | 35.00 |
| Hybrid 50/50 | 2.99 | 32.01 |

**Net positions** (load-payment savings minus charge, $ million/year).

| Rule | West | East |
|---|---:|---:|
| Load-ratio share | **−33.3** | +168.8 |
| Beneficiary pays | −27.3 | +162.9 |
| Flow based | −27.3 | +162.9 |
| Hybrid 50/50 | −30.3 | +165.9 |

West load is worse off under every rule, by the most ($33.3 million) under load-ratio share, which adds a charge to a zone already losing from higher prices.

**Beneficiary pays and West.** West load pays nothing and still loses $27.3 million, because its loss is a price effect, not a charge. "Roughly in proportion to benefits" can be read in two ways. If benefits mean the change in each party's payments, the losers are West load and East generators, and no allocation of a $35 million charge can compensate a $27.3 million price loss without transfers outside the tariff. If benefits mean the efficiency gain, $47.7 million, the allocation should follow who causes and who captures the cost savings, which again points to East load. Transfers and efficiency should be kept apart: an allocation rule can only distribute the revenue requirement; it cannot undo the price effects.

**Loop flow.** In a meshed network the upgrade changes flows on every parallel path in proportion to power transfer distribution factors. In the three-bus case from Problem Set 2, an injection at bus 1 and withdrawal at bus 3 splits between the direct line and the path through bus 2. A flow-based rule must decide which injections and withdrawals the new line's flow is attributed to, under which dispatch and for which hours. Different but defensible choices shift costs between zones, which is why flow-based methods are typically "solution based": tied to a particular study case.

**Large regional line.** A defensible answer: for a line with benefits that are diffuse, uncertain and long-lived, a hybrid gives a stable floor (load-ratio share) for benefits that forecasts cannot assign, and a targeted part (flow or beneficiary) for the benefits they can. Pure beneficiary pays on forecast price effects 40 years out shifts costs on assumptions that will be wrong. Pure postage stamp charges zones that may never use the line and weakens the incentive to site projects well. Any choice should be argued, with the forecast risk explicit.

## Problem 5: What the model leaves out

**Reliability drivers.** Reliability criteria require the system to serve load after the loss of a critical element under stressed conditions. The stress block is a single deterministic shortfall with independent outages ignored; it measures energy not served in one assumed event, not the criteria a planner must meet. A reliability-driven project is built because a violation is found in a study case, not because its avoided outage cost passes a ratio.

**Missed benefits.** Examples: reduced operating reserve and capacity requirements from larger import capability (measure with a reserve study or the Problem Set 6 lab); insurance against extreme weather and fuel events (measure with stress scenarios weighted by probability, or as avoided outage cost in tail events); reduced losses; avoided or deferred reliability projects; improved market competitiveness (lower markups when East is less import-constrained, measured with the Problem Set 5 tools); access to lower-cost future resources.

**Investment response.** With a 600 MW tie, new West wind can sell at East prices in more hours, so West wind entry increases; new East gas faces lower prices and capacity revenue, so East entry falls. The long-run benefit can be larger, if the line unlocks cheap resources a fixed-fleet study ignores, or smaller, if East would otherwise have built efficient new gas that closes the price gap on its own.

**East generators' loss.** It is a transfer to East load, not a resource cost: no extra fuel is burned and nobody's output becomes less valuable to society. A societal test counts only resource costs and benefits. It still matters politically and procedurally: incumbents who lose rents have standing to intervene in planning and siting proceedings, and their opposition is often why net-beneficial lines are delayed.

## Problem 6

No answer key. Check that each requirement is tied to a paragraph or section of a dated order or tariff version, that the learner separates requirements in effect from those under compliance or rehearing, and that the project comparison distinguishes the RTO's benefit metric from the societal benefit used here.
