# Solution Notes: Allocator Choice, Bill Distributions, and Investment Deferral

All results use the synthetic case. Every number below is printed by the [companion lab](../../../projects/energy-economics/utility-regulatory-economics/README.md) (`python ps6_case.py`) or by a short calculation on its output, and the calculations are checked by the lab's tests. Dollar figures are annual unless marked otherwise. Problem 6 has no answer key.

## Problem 1: Demand allocators

**Load factors.** Residential 456.62 / 830.83 = **0.550**; small commercial 285.39 / 536.24 = **0.532**; large power 399.54 / 451.33 = **0.885**. System 1,141.55 / 1,610.65 = **0.709**.

**Average and excess by hand.** A&E share = LF × (class share of average demand) + (1 − LF) × (class share of excess demand), where excess = NCP − average and LF is the system load factor.

- Average shares equal energy shares: 0.400, 0.250, 0.350.
- Excess: residential 830.83 − 456.62 = 374.21; small commercial 250.85; large power 51.79; total 676.85. Residential excess share 374.21 / 676.85 = 0.5529.
- Residential A&E = 0.7088 × 0.400 + 0.2912 × 0.5529 = 0.2835 + 0.1610 = **0.4445**. The lab gives 0.444524.

**Shares of primary plant.**

| Method | Residential | Small commercial | Large power |
|---|---:|---:|---:|
| 1CP | 0.4756 | 0.2582 | 0.2662 |
| 4CP | 0.4703 | 0.2597 | 0.2700 |
| 12CP | 0.4429 | 0.2624 | 0.2946 |
| NCP | 0.4569 | 0.2949 | 0.2482 |
| A&E | 0.4445 | 0.2851 | 0.2703 |
| Energy (reference) | 0.4000 | 0.2500 | 0.3500 |

Moving from 1CP to 12CP lowers the residential share by 3.3 points and raises large power by 2.8 points. Residential load is strongly summer peaking, so it is large in the one annual peak hour and much smaller at the winter and shoulder monthly peaks. Large power runs almost flat, so it is nearly as large at every monthly peak as at the annual one. Averaging twelve monthly peaks therefore weights the flat class more. 12CP is the right measure for plant whose cost is driven by energy throughout the year; 1CP or 4CP is closer for plant sized to the summer peak.

**NCP.** NCP is each class's own maximum, whenever it occurs. It measures the capacity needed to serve that class alone, which is the right driver for facilities dedicated to one class or a few customers (line transformers, secondary conductor). A substation serves all classes at once and is sized to their combined peak; summing NCPs (1,818.40 MW) overstates that peak (1,610.65 MW) by ignoring diversity, and charges the class whose peak is least coincident with the system's (small commercial here) for capacity it does not cause.

**A&E at LF = 1.** If LF = 1, the excess term has weight zero and A&E equals the average-demand share, which is the energy share. The weight on peak demand is only 1 − LF, so on a high load factor system A&E behaves mostly like an energy allocator. Using it for peak-sized capacity allocates that capacity largely by energy; whether that is acceptable is a policy judgment about whether energy use is also a driver of the capacity, not a result of the formula.

## Problem 2: Classifying secondary plant

**Minimum system.** Units: 60,000. Inventory cost: **$133.19 million**. Customer component: $1,180 × 60,000 = **$70.80 million**, a fraction of **53.16%**.

**Zero intercept.** The count-weighted regression gives an intercept of **$922.34** per unit and a slope of **$29.67 per kVA**. Customer component: $922.34 × 60,000 = $55.34 million, a fraction of **41.55%**.

**Applied to the $108 million pool.** Zero intercept moves **$44.87 million** to customer-related and leaves $63.13 million demand-related. Minimum system moves 0.5316 × 108 = $57.41 million. All-demand moves nothing.

**For and against.** For: some transformer, service and secondary cost is incurred to connect each customer however small its load, so a minimum-size unit approximates a cost that scales with customer count. Against: even the minimum unit carries load (10 kVA here), so part of its cost is caused by demand, and the smallest installed size may reflect current standards or reliability practice rather than the cost of a zero-load connection. Minimum system usually classifies more as customer-related because it counts the whole cost of the smallest unit, including its capacity; zero intercept extrapolates the cost curve to zero size, removing the capacity component.

**Classification is not rate design.** Classification decides which allocator distributes a cost among classes. Rate design then decides how a class recovers its revenue from its own customers. A class can be assigned customer-related cost and still recover it through a volumetric rate, a minimum bill or a demand charge; whether it should is a separate question about efficiency, equity and price signals.

## Problem 3: Class revenue responsibility

**Base case (12CP, zero intercept), $ million.**

| Pool | Residential | Small commercial | Large power | Total |
|---|---:|---:|---:|---:|
| Customer services (weighted customers) | 37.647 | 9.412 | 0.941 | 48.000 |
| Secondary, customer part (customers, secondary classes) | 39.888 | 4.986 | | 44.874 |
| Secondary, demand part (NCP, secondary classes) | 38.365 | 24.761 | | 63.126 |
| Primary and substations (12CP) | 50.495 | 29.916 | 33.589 | 114.000 |
| Energy-related (energy) | 12.000 | 7.500 | 10.500 | 30.000 |
| **Total** | **178.39** | **76.58** | **45.03** | **300.00** |

Class shares: residential 59.5%, small commercial 25.5%, large power 15.0%.

**Grid, $ million (residential / small commercial / large power).**

| Primary allocator | All demand | Zero intercept | Minimum system |
|---|---|---|---|
| 1CP | 169.50 / 88.71 / 41.79 | 182.12 / 76.09 / 41.79 | 185.64 / 72.57 / 41.79 |
| 4CP | 168.90 / 88.88 / 42.23 | 181.51 / 76.26 / 42.23 | 185.04 / 72.74 / 42.23 |
| 12CP | 165.78 / 89.19 / 45.03 | 178.39 / 76.58 / 45.03 | 181.92 / 73.05 / 45.03 |
| NCP | 167.37 / 92.89 / 39.74 | 179.99 / 80.28 / 39.74 | 183.51 / 76.75 / 39.74 |
| A&E | 165.96 / 91.78 / 42.26 | 178.58 / 79.16 / 42.26 | 182.10 / 75.64 / 42.26 |

Every cell sums to $300 million (checked in `test_ps6_case.py`). Ranges: residential $165.78 to $185.64 million (a span of $19.87 million, 11.1% of its base); small commercial $72.57 to $92.89 million ($20.32 million, 26.5%); large power $39.74 to $45.03 million ($5.29 million, 11.8%).

**Which lever.** For the two secondary classes, classification dominates: holding 12CP, moving from all-demand to minimum system shifts **$16.14 million** between them; holding zero intercept, the five primary allocators span only $3.72 million for residential and $4.18 million for small commercial. The reason is that the customer part goes by customer count, where residential has 89% of the secondary customers, while the demand part goes by NCP, where it has 61%. Large power takes no secondary plant, so only the primary allocator changes its bill, across a $5.29 million span.

**Per customer and per kWh.** Residential $445.99 per customer, 4.46 ¢/kWh; small commercial $1,531.50 per customer, 3.06 ¢/kWh; large power $90,061 per customer, 1.29 ¢/kWh. Large power's low per-kWh cost follows from its high load factor (its energy is spread over more hours of the same capacity), primary service (no secondary plant) and few customers per MWh. Comparing classes on ¢/kWh confuses unit revenue with cost causation; the test is whether each class's revenue matches the cost it causes under a defensible allocation.

**1CP with minimum system.** Residential responsibility rises from $178.39 million to $185.64 million: **+$7.25 million, +4.06%**. The proposal combines the two arguments most favorable to classes other than residential: capacity is sized to the single annual peak, when residential load is highest, and the smallest transformer is a customer cost.

## Problem 4: Who sees bill increases?

The current energy rate is **3.079 ¢/kWh**; with the $12 customer charge the sample's mean bill is $445.99, equal to base-case residential revenue per customer. The fixed charge recovers 32.3% of class revenue. The sample's mean usage is 9,808 kWh and its median 8,468 kWh. The rate is calibrated so that the sample, not the class, recovers revenue per customer: at the class's own 10,000 kWh per customer it would be 3.020 ¢/kWh. The lognormal's theoretical mean is 8,600 × exp(0.55²/2) = 10,004 kWh, so the 2% shortfall is sampling error (about 2.3 standard errors of the mean at n = 5,000); a larger or reseeded sample moves the rate, not the conclusions below.

| | A | B | C | D |
|---|---:|---:|---:|---:|
| New energy rate (¢/kWh) | 3.264 | 1.488 | 1.673 | 1.632 |
| Fixed share of revenue | 31.0% | 67.3% | 64.6% | 32.3% |
| Mean change ($) | +18.12 | 0.00 | +18.12 | 0.00 |
| p10 change ($) | +7.66 | −116.36 | −84.72 | −40.14 |
| p50 change ($) | +15.65 | +21.32 | +36.97 | −5.53 |
| p90 change ($) | +31.64 | +90.10 | +97.75 | +46.66 |
| p10 change (%) | +2.8 | −17.3 | −12.6 | −8.2 |
| p50 change (%) | +3.9 | +5.3 | +9.1 | −1.6 |
| p90 change (%) | +4.7 | +33.2 | +36.0 | +10.5 |
| Share rising | 100% | 60.2% | 68.7% | 43.3% |
| Share rising over 10% | 0% | 40.5% | 48.5% | 11.3% |

(D's fixed share is the customer charge only; its demand charge recovers a further share.)

**Scenario A.** Only the energy rate changes, and it rises, so every bill rises in proportion to kWh. The customer charge is a larger share of a small user's bill, so the same per-kWh increase is a smaller percentage of that bill: 2.8% at the 10th percentile against 4.7% at the 90th.

**Scenario B.** The bills are equal where $25 × 12 + 1.488¢ × kWh = $12 × 12 + 3.079¢ × kWh, which gives a break-even of **9,808 kWh**. A revenue-neutral shift from the energy rate to the fixed charge must leave the mean bill unchanged; since the bill is linear in kWh, the customer with mean usage is the one whose bill does not move. Usage is right-skewed (lognormal), so the mean exceeds the median and **60.2%** of customers use less than the mean; exactly those customers see increases. By usage quintile, the shares rising are 100%, 100%, 100%, 0.9% and 0%. 40.5% of customers see increases above 10%, all of them among the lowest-usage 41% of the sample.

**Scenario D.** The demand charge adds $48 per billing kW per year and the energy rate falls by 1.4475 ¢/kWh. A customer's bill change is kWh × (48 / (8,760 × LF) − 0.014475), which is positive when the customer's load factor is below about **0.38**, whatever its usage. Load factor, not usage, decides who pays more, which is why the share rising is 41.5% to 44.9% in every quintile. In this sample load factor is drawn independently of usage. Before claiming a demand charge helps or harms low-income customers, one needs the joint distribution of income and load factor from metered interval data (for example, whether low-income households have electric heat, older appliances, or occupancy patterns that lower or raise their load factor), not a usage-only proxy.

**A, B and C compared.** The allocator change (A) raises the median bill by $15.65 and moves no customer by more than 10%. The rate design change (B) raises the median bill by $21.32 with no change in class revenue, and its tails run from −$116 to +$90. Combining them (C) gives a median of +$36.97 and nearly half the class above +10%. Rate design matters more both for the typical customer and at the tails. A and C have the same class-average change (+$18.12) because the class revenue is the same, which is why a class-average bill impact cannot show who is affected by a rate design.

## Problem 5: When does deferring an upgrade pay?

**Carrying cost.** CRF(7%, 40) = **0.075009**; annual carrying cost = $10,000,000 × 0.075009 = **$750,091**. The 20-year annuity factor at 7% is 10.5940, so building now costs $750,091 × 10.5940 = **$7,946,479** in present value. Break-even overload = 750,091 / 250,000 = **3.00 MW**: one year of waiting at more than 53.0 MW costs more than one year of carrying the new transformer.

**Optimal policy.** Expected cost **$4,535,353**; build now $7,946,479; never build $17,758,978. Value of waiting = 7,946,479 − 4,535,353 = **$3,411,126**. The planner should not build this year: today's peak is 4 MW below the rating and waiting costs nothing until the load exceeds it.

**Timing.** The upgrade is built within the horizon with probability **99.15%**, in year 5 or earlier with probability **50%**, and in year **7.02** on average given that it is built. In year 3 the highest possible load is 46 × 1.06³ = 54.79 MW, which is above the optimal year-3 trigger; in year 2 the highest is 46 × 1.06² = 51.69 MW, too little overload to justify committing $750,091 a year for the rest of the horizon. Year 3 is therefore the earliest build, with probability 0.5³ = 12.5%.

**Decomposition.** With certain 2.5% growth, the best plan builds in year 6 at an expected cost of $4,849,980, so waiting is worth 7,946,479 − 4,849,980 = **$3,096,499** even without uncertainty. Uncertainty adds **$314,627**, the remainder of the $3,411,126 value of waiting. The fixed plan (build in year 6) costs **$5,433,077** when load is in fact uncertain; the value of flexibility, the gain from waiting and deciding on observed load rather than committing to a date, is 5,433,077 − 4,535,353 = **$897,724**.

**Simple rules.**

| Rule | Expected cost | Above optimum |
|---|---:|---:|
| Optimal lattice policy | $4,535,353 | 0 |
| Best constant trigger (53.5 MW) | $4,535,501 | $148 |
| Fixed build date (year 6) | $5,433,077 | $897,724 |
| Build when peak reaches 50 MW | $5,316,809 | $781,456 |

The myopic trigger is 53.0 MW; the best constant trigger on the 0.5 MW grid is 53.5 MW and comes within $148 (0.003%) of the optimum. The lattice's year-by-year triggers vary between 53.5 and 56.9 MW only because the lattice has few nodes in each year near the trigger. Building at the rating wastes money because at 50 MW the overload cost is zero: in this model an overload below 3 MW is cheaper than the carrying cost of the new unit. A real planning criterion may forbid any overload, which turns the trigger into the rating (see 8 below).

**Monte Carlo.** Optimal policy: $4,536,462, standard error $10,045, $1,109 or **0.11** standard errors above the exact value. Best trigger: $4,536,606, standard error $10,043, 0.11 standard errors above. Both use the same seed and paths, which is why their errors are nearly identical.

**Sensitivities.**

| Case | Optimal cost | Value of waiting | Value of flexibility | Build now? | Built within horizon |
|---|---:|---:|---:|---|---:|
| Spread 0 (certain growth) | 4,849,980 | 3,096,499 | 0 | No | 100% |
| Base (spread 0.035) | 4,535,353 | 3,411,126 | 897,724 | No | 99.1% |
| Spread 0.06 | 4,339,506 | 3,606,973 | 1,738,950 | No | 93.8% |
| Discount rate 5% | 4,508,539 | 2,754,208 | 965,163 | No | 99.2% |
| Capital $15 million | 6,398,544 | 5,521,174 | 1,122,403 | No | 97.8% |
| Overload $500,000/MW-year | 4,855,324 | 3,091,155 | 1,228,557 | No | 99.4% |
| Today's peak 52 MW | 7,301,472 | 645,006 | 411,276 | No | 99.97% |
| Today's peak 56 MW | 7,946,479 | 0 | 0 | Yes | 100% |

More uncertainty raises both values, because waiting lets the planner avoid building on paths where load stalls. A higher capital cost raises them too. A higher overload cost lowers the value of waiting, because each year of overload costs more. A 5% discount rate lowers it too, because the capital recovery factor falls and building now becomes cheaper relative to waiting. Both raise the value of flexibility, because committing to the wrong date becomes more expensive. Deferral stops paying when the load is already well above the trigger: at 56 MW the overload is 6 MW, twice the break-even, and the planner builds now.

**What the model leaves out.** (1) Construction lead time: if the decision must be made two or three years before the unit is in service, the trigger moves down, because the planner must act on a forecast. (2) A non-wires alternative (demand response, storage, load transfer) that can cap the overload at a lower annual cost: the effective overload cost falls and the trigger moves up, or the upgrade is avoided. (3) A planning criterion that allows no overload, or a probabilistic reliability standard: the overload cost becomes a constraint and the trigger falls to the rating or below. Others: escalating construction costs (favor building earlier), cost recovery that rewards capital over operating spending (a utility incentive to build earlier than this social-cost model would), and correlated load growth across substations sharing one budget.

## Problem 6

No answer key. A strong source register quotes the allocator and classification language from the cost-of-service study exhibit, separates each party's proposal from the commission's ruling, and states when the record contains no customer-level bill analysis or no deferral analysis rather than filling the gap with this problem set's synthetic numbers.
