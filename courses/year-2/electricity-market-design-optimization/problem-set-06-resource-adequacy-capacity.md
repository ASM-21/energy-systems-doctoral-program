# Problem Set 6: Resource Adequacy, Accreditation, and Capacity Mechanisms

**Level:** Advanced graduate  
**Suggested effort:** 6–7 hours  
**Prerequisites:** Y2-04 Problem Sets 1 and 5, Y2-01 Problem Set 5 (probability and stochastic processes), and the scarcity-pricing step of the [market-design sequence](../../../projects/energy-economics/market-design-sequence/README.md)  
**Computational companion:** [Resource adequacy, accreditation, and capacity markets](../../../projects/energy-economics/resource-adequacy-capacity/README.md); background in the [stochastic resource-adequacy screen](../../../projects/power-systems/stochastic-adequacy/README.md)

Energy markets pay for energy and reserves. Resource adequacy asks a different question: will there be enough capacity, in enough hours, to make shortages rare? This assignment builds the probabilistic tools planners use to answer that question, shows what a reliability standard implies about the value of lost load, and follows the answer into accreditation and a capacity auction. All data are synthetic. Problem 6 moves to PJM's actual rules and has no answer key.

## Case

**Hand system (Problem 1).** Three two-state units with independent forced outages: G1 and G2 are 100 MW each with forced outage rate (FOR) 0.05; G3 is 50 MW with FOR 0.10. Four load hours: 140, 180, 210 and 240 MW.

**Synthetic fleet (Problems 2–5).** Eighteen units, 1,250 MW installed: three 150 MW baseload units (FOR 0.06), seven 80 MW combined cycles (FOR 0.05) and eight 30 MW peakers (FOR 0.08). Load is a deterministic 8,760-hour profile with a 1,000 MW peak at hour 17 on a summer day. A 1 MW solar plant follows a deterministic profile that peaks at solar noon. Outages are independent across units and hours.

**Economic parameters.** Cost of new entry (CONE) for a peaker: $120,000/MW-year. Energy and ancillary service net revenue outside shortage hours (E&AS): $40,000/MW-year. Value of lost load (VOLL): $10,000/MWh. Peaker marginal cost: $80/MWh.

**Definitions.** For net load L, LOLP = P(available capacity < L). LOLH sums hourly LOLP over the year (hours/year). LOLE sums, over days, the LOLP at the day's peak net load (days/year). EUE sums hourly expected unserved energy, E[max(L − available, 0)] (MWh/year). "Perfect capacity" is always available. The reliability standard is LOLE ≤ 0.1 days/year.

## Problem 1: The capacity outage probability table

1. Build the capacity outage probability table for the hand system: every possible MW on outage and its probability. Check that the probabilities sum to one.
2. For each load hour compute LOLP and expected unserved energy. Report LOLH and EUE for the four hours.
3. Compute the system's unforced capacity, UCAP = Σ capacity × (1 − FOR). A deterministic check compares UCAP to load. Which hours pass it, and what is their LOLP? State precisely what the deterministic check gets wrong.
4. LOLP is the same at 210 MW and 240 MW, but expected unserved energy nearly doubles. Explain why, and say which metric a customer exposed to shortages would care about.
5. Replace G3 with two independent 25 MW units at the same FOR. Predict, then compute, LOLP and expected unserved energy at 140 MW. Explain why the two metrics move in opposite directions.

## Problem 2: Reliability of the synthetic fleet

Use the lab (`reliability_metrics`, `perfect_capacity_for_target`).

1. Report the fleet's installed reserve margin, UCAP reserve margin, LOLE, LOLH and EUE. Express EUE in parts per million of annual energy.
2. Explain how LOLE can be well under LOLH but more than a quarter of it. What does each count?
3. Find the perfect capacity that brings LOLE to 0.1 days/year. Report LOLH, EUE and the implied UCAP reserve margin at that point.
4. Day-based LOLE in this model moves in small jumps as capacity is added. Explain why, and why EUE does not.
5. Two systems have the same LOLE. One has shortages that are rare and deep, the other frequent and shallow. Which metric separates them? Name one planning decision that turns on the difference.

## Problem 3: What a reliability standard is worth

1. Let K be perfect capacity added at cost CONE per MW-year, and expected outage cost be VOLL × EUE(K). Show that dEUE/dK = −LOLH(K). Derive the condition for the cost-minimizing K and interpret it in words.
2. Find the optimal K with the lab's parameters. Report LOLH, LOLE and EUE at the optimum, and the change in annual cost (capacity plus expected outage cost) relative to the base fleet, both at the optimum and at the 0.1 days/year standard.
3. Compute the VOLL at which the 0.1 days/year standard would be the optimum. Compare it with the $10,000/MWh assumption and with the order of magnitude of published VOLL estimates you can find (cite your source with a date).
4. Give three reasons a planner might keep a standard far stricter than this calculation suggests, and for each say whether it is a reason to change VOLL, to change the metric, or to change the model.
5. **Energy-only benchmark.** With prices at VOLL during shortages, how many shortage hours per year does a peaker need to recover CONE? Compare that with LOLH at the optimum and at the standard. Compute the "missing money" per MW-year if capacity is held at the standard and shortage prices are at VOLL, and relate it to net CONE.

## Problem 4: Accreditation

1. A new 150 MW unit and five new 30 MW units have the same UCAP (141 MW) at FOR 0.06. Compute each option's ELCC against the base fleet using EUE. Explain the difference and what it means for accrediting capacity by UCAP.
2. Add solar in five 100 MW tranches. Measure each cumulative solar fleet against the base fleet's reliability, then report each tranche's marginal ELCC (the difference between adjacent cumulative values) and the average ELCC of the cumulative fleet. Explain why marginal ELCC falls as solar grows, and why the timing of the load peak (hour 17) matters.
3. Repeat part 2 using day-based LOLE as the ELCC metric. Where do the two sequences differ, and why? What should an accreditation method require of its metric?
4. A market accredits every solar plant at the marginal ELCC of the last tranche. Compare total accredited solar MW with the cumulative ELCC at 500 MW. Who gains and who loses relative to accreditation at average ELCC, and which rule gives efficient entry signals?
5. Independent outages are this model's strongest assumption. Describe how correlated cold-weather outages of gas-fired units would change the ELCC of the baseload, combined-cycle and peaker classes, and why UCAP from historical forced outage rates would miss it.

## Problem 5: Capacity demand curves and the auction

The lab's stylized demand curve prices UCAP at 1.5 × net CONE below 95% of the reliability requirement, falls linearly to net CONE at 100% and to zero at 105%. The requirement is the base fleet's UCAP plus the perfect capacity found in Problem 2.3. Offers (UCAP MW, $/MW-day): baseload 423.0 at 40; combined cycle 532.0 at 90; peakers 220.8 at 160; demand response 30 at 180; new entry 300 at net CONE.

1. Convert net CONE to $/MW-day. Clear the auction with all offers. Report the price, quantity, and who clears. Explain why the price equals net CONE.
2. Suppose new entry cannot participate in this auction. Clear it with and without demand response. Report prices and total capacity payments per year, and explain why 30 MW of demand response changes payments by far more than 30 MW times the price.
3. Compare a vertical demand curve at the requirement with the sloped curve. How does each respond to a 50 MW shortfall and a 50 MW surplus? Relate the comparison to price volatility and to the exercise of market power from Problem Set 5.
4. Explain why a capacity market and an energy market with prices at VOLL during shortages are, in this model, two ways to pay the same missing money. Name two features of real markets that break the equivalence.
5. The requirement here is a single number. In practice it depends on the load forecast, the reserve margin study and the accreditation method. Trace how an error of 1% in the load forecast would propagate to the clearing price in the short-run case.

## Problem 6: PJM's rules (primary sources, no answer key)

Use only official PJM, FERC and Independent Market Monitor documents. For every item record the document title, version or revision number, effective date, section or page, and access date.

1. Identify the current PJM manual that governs the capacity market and the one that governs the reserve requirement study. Record the reliability criterion PJM uses for its installed reserve margin study and how it is defined.
2. Find the Variable Resource Requirement (VRR) curve parameters for the most recent Base Residual Auction: the quantity and price of each point, in the units the source uses. Plot it against this assignment's stylized curve, normalized by the reliability requirement and net CONE.
3. Find PJM's current accreditation method and the ELCC class ratings for the latest delivery year. Locate the FERC order that accepted the method. Record the docket number and order date.
4. Find the planning parameters and results report for the most recent Base Residual Auction. Record the RTO clearing price, the reliability requirement and the cleared reserve margin. If a price cap or floor applied, identify the filing or settlement that set it.
5. In one page, compare PJM's design with the model in this problem set: what the model leaves out, which omission matters most for the clearing price, and one empirical question the omission raises.

## Reading

- Billinton, Roy, and Ronald N. Allan. *Reliability Evaluation of Power Systems*, 2nd ed. Plenum Press, 1996. Chapters on generating capacity and the capacity outage probability table.
- Garver, L. L. "Effective Load Carrying Capability of Generating Units." *IEEE Transactions on Power Apparatus and Systems* PAS-85, no. 8 (1966).
- Stoft, Steven. *Power System Economics*, Part 2 on reliability and investment.
- Cramton, Peter, and Steven Stoft. "A Capacity Market that Makes Sense." *The Electricity Journal* 18, no. 7 (2005).
- Joskow, Paul L. "Capacity Payments in Imperfect Electricity Markets: Need and Design." *Utilities Policy* 16, no. 3 (2008).

Verify editions and page ranges against the publisher before citing. Textbooks explain the methods; only PJM's manuals, tariff and FERC orders establish current rules.

## Deliverables

A short report answering Problems 1–5 with the lab's output attached, a plot of marginal and average solar ELCC, the Problem 6 source register, and the one-page comparison.
