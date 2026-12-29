# Problem Set 6: Allocator Choice, Bill Distributions, and Investment Deferral

**Level:** Graduate applied regulatory economics  
**Suggested effort:** 4–5 hours  
**Prerequisites:** Problem Sets 2 and 4; the Problem Set 5 docket selected for the case study  
**Computational companion:** [Utility regulatory economics](../../../projects/energy-economics/utility-regulatory-economics/README.md), `ps6_case.py` and the three extension modules

Problem Set 2 allocated each cost pool with one stated determinant. Actual cost-of-service studies choose among several defensible allocators and classification methods, and the choice moves millions of dollars between classes before any rate is designed. Problem Set 4 valued a project with a fixed start date. Distribution upgrades are usually lumpy and can often wait a year. This assignment asks three questions on one synthetic system: how much does allocator choice change class revenue, which customers inside a class see their bills rise when the class revenue or the rate structure changes, and when does deferring an upgrade pay? Problem 6 has no answer key.

All data in this problem set are **synthetic**. The hourly class loads come from smooth seasonal and daily shape formulas, the transformer inventory and costs are invented for teaching, and the customer sample is drawn from stated distributions. None of it describes any utility.

## Case

A distribution utility has three classes and an annual distribution revenue requirement of **$300 million** in four functional pools.

| Class | Customers | Annual energy (MWh) | Customer-cost weight |
|---|---:|---:|---:|
| Residential | 400,000 | 4,000,000 | 1 |
| Small commercial | 50,000 | 2,500,000 | 2 |
| Large power (primary service) | 500 | 3,500,000 | 20 |

| Pool | $ million | Allocation |
|---|---:|---|
| Customer services (meters, service drops, billing) | 48 | Weighted customers, all classes |
| Secondary plant (line transformers, secondary conductor) | 108 | Classified into customer and demand parts; both parts go to the two secondary classes only |
| Primary lines and substations | 114 | A demand allocator, all classes |
| Energy-related O&M | 30 | Annual energy, all classes |

The customer part of secondary plant is allocated by unweighted customer count and the demand part by class NCP, both over residential and small commercial only, because large power customers own their transformation. The base case uses **12CP** for primary plant and **zero-intercept** classification for secondary plant.

The lab builds 8,760 hourly loads for each class (scaled to the energies above) and reports these determinants (MW):

| Class | Average | NCP | 1CP | 4CP | 12CP |
|---|---:|---:|---:|---:|---:|
| Residential | 456.62 | 830.83 | 766.04 | 744.67 | 628.53 |
| Small commercial | 285.39 | 536.24 | 415.87 | 411.13 | 372.38 |
| Large power | 399.54 | 451.33 | 428.74 | 427.58 | 418.10 |
| System | 1,141.55 | (sum 1,818.40) | 1,610.65 peak | | |

The four highest monthly system peaks fall in June through September.

Synthetic line-transformer inventory used to classify secondary plant:

| kVA | 10 | 25 | 50 | 75 | 100 | 167 |
|---|---:|---:|---:|---:|---:|---:|
| Installed cost per unit ($) | 1,180 | 1,700 | 2,380 | 3,120 | 3,950 | 5,880 |
| Units | 9,000 | 22,000 | 18,000 | 6,000 | 3,000 | 2,000 |

**Residential bill sample.** 5,000 synthetic customers, seed 2603: annual kWh lognormal with median 8,600 kWh and log standard deviation 0.55; each customer's monthly billing demand is annual kWh / 8,760 divided by a load factor drawn uniformly from 0.25 to 0.55. The current tariff is a $12.00 monthly customer charge plus an energy rate set so the sample recovers the base-case residential revenue per customer. Bills are distribution charges only.

**Substation deferral.** A substation transformer is rated 50 MW; this year's peak is 46 MW. Each year the peak is multiplied by 1.06 or 0.99 with equal probability (expected growth 2.5% a year). A replacement costs $10 million, has a 40-year life, and is recovered as a level annual carrying cost at the 7% discount rate, paid at the end of each year from the year it is built to the end of a 20-year study horizon. Until it is built, every MW of peak above the rating costs $250,000 a year (a stylized stand-in for load transfers, emergency switching, accelerated aging and reliability risk), paid at year end. At the start of each year the planner sees that year's peak and decides to build now or wait. Building is irreversible.

## Problem 1: Demand allocators

1. Compute each class's load factor (average / NCP) and the system load factor (average / system peak).
2. Compute the residential share of primary plant under average and excess by hand from the table, and check it against the lab. State the formula.
3. Report each class's share of primary plant under 1CP, 4CP, 12CP, NCP and A&E. Which class gains most from moving from 1CP to 12CP, and why does a high load factor class pay more under 12CP than under 1CP on a summer-peaking system?
4. NCP gives large power its lowest share. Explain what NCP measures and why it is a better match for facilities near the customer than for substations that serve many classes.
5. Average and excess is sometimes described as giving weight to both energy and peak. Show that with a system load factor of 1 it reduces to an energy allocator, and say what that implies about using it for capacity that is sized to the peak.

## Problem 2: Classifying secondary plant

1. Compute the minimum-system customer component by hand: the smallest unit's cost times the number of units, as a share of the installed inventory cost.
2. Use the lab to fit the zero-intercept regression (cost per unit on kVA, weighted by units). Report the intercept, slope and customer fraction.
3. Apply each fraction to the $108 million secondary pool. How many dollars move from demand-related to customer-related under each method, compared with classifying all of it as demand?
4. Give one argument for and one against treating the cost of a minimum-size transformer as caused by the number of customers. Why does the minimum-system method usually classify more cost as customer-related than zero-intercept?
5. A customer-related classification of secondary plant does not by itself require a high fixed charge. Explain the difference between cost classification and rate design.

## Problem 3: Class revenue responsibility

1. Run the base case. Report each pool's allocation by class and each class's total, and verify that the totals reconcile to $300 million.
2. Report the 15 class totals for every pair of demand method and classification. Report each class's range across the grid.
3. Which lever moves more revenue for residential and small commercial customers, the primary demand allocator or the secondary classification? Which lever is the only one that matters for large power, and why?
4. Express each class's base-case revenue per customer and per kWh. Explain why revenue per kWh is a poor test of whether a class "pays its fair share".
5. A party in a rate case proposes 1CP with minimum-system classification. Compute the change in residential revenue responsibility relative to the base case, in dollars and percent, and say which cost-causation argument the proposal rests on.

## Problem 4: Who sees bill increases?

Use the 5,000-customer residential sample and the current tariff. In each scenario the energy rate is recalibrated so the sample recovers its class revenue target.

| Scenario | Class revenue | Customer charge | Demand charge |
|---|---|---:|---:|
| A | 1CP with minimum system (Problem 3.5) | $12 | none |
| B | Base case (revenue neutral) | $25 | none |
| C | 1CP with minimum system | $25 | none |
| D | Base case (revenue neutral) | $12 | $4/kW-month |

1. Report the current and new energy rates, the mean bill change, the 10th, 50th and 90th percentile dollar and percent changes, the share of customers whose bill rises, and the share whose bill rises by more than 10%.
2. In Scenario A every customer's bill rises. Explain why, and why the percent increase is smaller for small users.
3. Scenario B is revenue neutral, yet most customers' bills rise. Find the break-even usage, explain why it equals the sample's mean usage, and use the shape of the usage distribution to explain why more than half of customers are above the break-even bill. Report the share of rising bills by usage quintile.
4. In Scenario D the share of rising bills is nearly flat across usage quintiles. What customer characteristic drives the bill change instead, and what would you need to know about that characteristic before claiming a demand charge helps or harms low-income customers?
5. Compare Scenarios A, B and C. Which change, the allocator or the rate design, matters more for the typical customer, and which for customers at the tails? Explain why a class-average bill impact, which is the same in A and C, hides the difference.

## Problem 5: When does deferring an upgrade pay?

1. Compute the capital recovery factor, the annual carrying cost, and the present value at year 0 of building now. Compute the break-even overload (MW above rating) at which one year's overload cost equals one year's carrying cost.
2. Solve the build-or-wait problem with the lab. Report the optimal expected cost, the cost of building now, the cost of never building, and the value of waiting. Should the planner build this year?
3. Report the probability that the upgrade is built within the horizon, the probability it is built in year 5 or earlier, and the expected build year given that it is built. Explain why the earliest possible build is year 3, using the load after three up moves.
4. Separate the value of waiting into the part that exists even with certain 2.5% growth and the part due to uncertainty. Then compute the value of flexibility: the cost of a fixed build date planned on the expected-growth path, evaluated under uncertainty, minus the optimal cost.
5. Compare three simple rules with the optimum: build when the peak first reaches the rating, the myopic trigger (rating plus the break-even overload), and the best constant trigger on a 0.5 MW grid from 50 to 60 MW. Which comes closest, and why does building at the rating waste money in this model?
6. Run the seeded Monte Carlo (20,000 paths, seed 2603) for the optimal policy and the best trigger. Report each estimate, its standard error, and its distance from the exact value in standard errors.
7. Report how the value of waiting, the value of flexibility and the build decision change with load spread (0, 0.035, 0.06), the discount rate (5%), capital cost ($15 million), the overload cost ($500,000/MW-year), and today's peak (52 and 56 MW). In which case does deferral stop paying?
8. List three things the model leaves out that would change the answer for a real substation (for example, lead time, a non-wires alternative, or a reliability criterion that does not allow overloads), and say in which direction each would move the trigger.

## Problem 6: The Problem Set 5 docket (primary sources, no answer key)

Use the public Pennsylvania proceeding you selected for Problem Set 5. Record for each item the document title, docket number, party, filing or order date, page or exhibit, and access date. If the record does not contain an item, say so; do not substitute another utility's figures.

1. The class cost-of-service study's allocator for primary distribution plant and for substations, and the classification method for line transformers and secondary conductor. Note which parties proposed alternatives and what the commission adopted, if it ruled.
2. The proposed and approved residential customer charge, and any customer-level bill impact analysis in the record (distribution of impacts, not only the class average).
3. Any distribution project in the record justified by deferral, load growth or a planning criterion, with its stated need date, cost and alternatives considered. In one page, compare its timing logic with the model in Problem 5.

## Reading

- National Association of Regulatory Utility Commissioners. *Electric Utility Cost Allocation Manual*. NARUC, 1992. The chapters on distribution plant classification and demand allocation.
- Lazar, Jim, Paul Chernick, William Marcus, and Mark LeBel. *Electric Cost Allocation for a New Era: A Manual*. Regulatory Assistance Project, January 2020.
- Borenstein, Severin. "The Economics of Fixed Cost Recovery by Utilities." Energy Institute at Haas Working Paper WP-272R, revised July 2016; published in *The Electricity Journal* 29(5), 2016.
- Dixit, Avinash K., and Robert S. Pindyck. *Investment under Uncertainty*. Princeton University Press, 1994. Chapters 1 and 2 on irreversibility and the option to wait.

The two manuals describe methods in use and the arguments made for and against each; neither is a rule. Only the commission's orders and the approved tariff establish what a Pennsylvania utility actually uses.

## Deliverables

A short report answering Problems 1–5 with the lab's JSON output attached (`python ps6_case.py --output-json ps6.json`), the 15-cell class revenue table, a bill-change table for the four scenarios, a one-page deferral memo with the sensitivity table, and the Problem 6 source register with the one-page timing comparison.
