# Problem Set 7: Transmission Planning, Benefits, and Cost Allocation

**Level:** Advanced graduate  
**Suggested effort:** 5–6 hours  
**Prerequisites:** Y2-04 Problem Sets 2 and 6, and the two-zone congestion step of the [market-design sequence](../../../projects/energy-economics/market-design-sequence/README.md)  
**Computational companion:** [Transmission expansion benefits and cost allocation](../../../projects/power-systems/transmission-expansion-benefits/README.md)

A transmission line changes prices in every hour it relieves, so it creates winners and losers even when it lowers total cost. Planners have to answer two separate questions: is the line worth building, and who should pay for it? This assignment answers both on a synthetic two-zone system, then asks how far the answers survive contact with uncertainty, network physics and the rules FERC and PJM actually use. Problem 6 has no answer key.

## Case

Two zones joined by one tie. **West** exports; **East** imports. Load is inelastic. The existing tie carries 300 MW; the candidate upgrade raises it to 600 MW at an annual revenue requirement (annualized capital plus operations) of **$35 million**. Unserved energy is valued at VOLL = $10,000/MWh; a zone short of supply is priced at an administrative shortage price of $2,000/MWh.

| Offer | Zone | MW | $/MWh |
|---|---|---:|---:|
| West wind | West | 600 (availability by block) | 0 |
| West coal | West | 500 | 25 |
| West CT | West | 100 | 70 |
| East CC | East | 900 | 40 |
| East steam | East | 400 | 55 |
| East CT | East | 300 | 90 |

| Block | Hours | West load (MW) | East load (MW) | Wind available (MW) |
|---|---:|---:|---:|---:|
| Stress | 12 | 320 | 1,950 | 120 |
| Peak | 1,488 | 300 | 1,650 | 220 |
| Shoulder | 3,650 | 250 | 1,250 | 320 |
| Off-peak | 3,610 | 200 | 850 | 400 |

Scenarios scale the base case: **low gas** and **high gas** multiply every gas-fired cost (West CT and all East units) by 0.7 and 1.4; **wind growth** multiplies wind availability by 1.5; **load growth** multiplies both zones' load by 1.06.

## Problem 1: One block by hand

Take the **Peak** block.

1. Clear it with the 300 MW tie. Report the flow, both zone prices, each unit's output and the hourly production cost.
2. Clear it with the 600 MW tie. Explain why the tie is no longer binding.
3. For each case compute, per hour: load payments by zone, generator rents by zone, and congestion rent. Verify that load payments equal generator payments plus congestion rent.
4. Compute the hourly change in production cost and show that it equals the sum of the changes in load surplus, generator rents and congestion rent.
5. West load is worse off after the upgrade. Explain why in one sentence, and say who in West is better off.

## Problem 2: Annual benefits and who gets them

Use the lab for the full year.

1. Report annual production cost, unserved energy and outage cost with each tie, and the societal benefit of the upgrade split into production cost savings and avoided outage cost.
2. Report the change in load payments, generator rents and congestion rent by zone. Which party's change is largest in magnitude? How does it compare with the societal benefit?
3. Without the upgrade the tie is congested in every block. Report congestion rent before and after. In PJM, congestion rent funds financial transmission rights, and auction revenue rights return much of it to load. If all congestion rent went to East load, what would East load's net gain from the upgrade be?
4. Twelve stress hours account for the avoided outage cost and a large share of East's load savings. Explain why, and why that makes the beneficiary calculation sensitive to the shortage price.
5. A generator developer in West argues the upgrade should be paid by the generators it benefits. Evaluate the argument using your numbers. What incentive problem would generator-funded network upgrades create?

## Problem 3: Is it worth building?

1. Compute the base-case benefit-cost ratio. Then report it for each scenario.
2. Weight the scenarios 0.40 base and 0.15 each for the other four. Report the expected benefit and benefit-cost ratio. Under which scenario would building be a mistake in hindsight, and by how much per year?
3. Explain why the upgrade's value rises with gas prices and with wind growth, and why its East load-payment savings do not change in the wind-growth scenario.
4. A smaller upgrade to 450 MW would cost $20 million/year. Compute its benefit and benefit-cost ratio, and the incremental ratio of going from 450 MW to 600 MW. Which would you recommend, and why is an incremental test needed even when both projects pass a total-ratio screen?
5. A planner uses a benefit-cost threshold above 1.0 (for example 1.25). Give two reasons for a threshold above 1, and one cost of using one.

## Problem 4: Who pays?

1. Allocate the $35 million revenue requirement under each of the lab's four rules. Report each zone's charge.
2. For each rule compute each zone's net position: load-payment savings minus allocated charge. Which rule leaves any zone's load worse off, and by how much?
3. Under beneficiary pays, West load is charged nothing but is still worse off. Is that consistent with the principle that costs should be allocated roughly in proportion to benefits? Distinguish load-payment changes (transfers) from production cost savings (efficiency).
4. In a two-zone radial system, a flow-based rule assigns the whole line to East. Using the three-bus DC-OPF model from Problem Set 2, explain how loop flow makes flow-based allocation non-trivial and why the answer depends on the dispatch assumed.
5. Postage-stamp (load-ratio) allocation is easy and stable but charges zones that may not benefit. Beneficiary pays is targeted but depends on forecast prices. Argue for one of them, or for the hybrid, for a large regional line with benefits spread over 40 years.

## Problem 5: What the model leaves out

1. Reliability-driven upgrades are built to meet planning criteria (such as surviving the loss of any single element) regardless of a benefit-cost ratio. Explain how the stress block stands in for that motivation here and why it is a weak stand-in.
2. List three benefits that a production cost comparison like this one misses (for example, reduced reserve requirements or insurance against extreme events), and say how each could be measured.
3. The model holds generation fixed. Explain how a 600 MW tie would change the investment signal for new wind in West and new gas in East, and why the long-run benefit could be larger or smaller than the short-run one.
4. Lower East prices reduce the capacity and energy revenue of East generators by $153.7 million per year. Explain why this loss is not a cost of the line in a societal benefit-cost test, and why it nonetheless matters for whether the line gets built.

## Problem 6: FERC and PJM rules (primary sources, no answer key)

Record for each item the document title, docket or version number, issue or effective date, paragraph or section, and access date.

1. FERC Order No. 1000: state its regional planning and cost allocation requirements, including the cost allocation principles it sets out.
2. FERC Order No. 1920 and any rehearing order: the long-term planning horizon, the benefits transmission providers must consider, and the cost allocation provisions. Note which requirements are in effect and which are subject to compliance filings or litigation.
3. PJM's Regional Transmission Expansion Plan process: identify the governing manual and the criteria for reliability-driven and market efficiency projects. Record the benefit metric and threshold PJM uses for market efficiency projects.
4. PJM's Open Access Transmission Tariff, Schedule 12: the cost allocation method for regional facilities and for lower-voltage facilities.
5. Choose one project from a recent PJM RTEP window. Record its stated driver, cost estimate, and assigned cost allocation by zone. In one page, compare its benefit and allocation logic with this problem set's.

## Reading

- Kirschen, Daniel S., and Goran Strbac. *Fundamentals of Power System Economics*, 2nd ed. Wiley, 2018, the chapter on investing in transmission.
- Hogan, William W. "Contract Networks for Electric Power Transmission." *Journal of Regulatory Economics* 4, no. 3 (1992).
- Joskow, Paul L., and Jean Tirole. "Transmission Rights and Market Power on Electric Power Networks." *RAND Journal of Economics* 31, no. 3 (2000).

Verify bibliographic details against the publisher before citing. Only FERC orders and PJM's tariff and manuals establish the current rules.

## Deliverables

A short report answering Problems 1–5 with the lab's output attached, a table of benefits and net positions by rule, and the Problem 6 source register with the one-page project comparison.
