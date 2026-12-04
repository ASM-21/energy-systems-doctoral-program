# Problem Set 5: Market Power, Pivotal Suppliers, and Mitigation

**Level:** Advanced graduate  
**Suggested effort:** 5–6 hours  
**Prerequisites:** Y2-04 Problem Sets 1 and 4, Y1-02 welfare analysis, and introductory game theory (Nash equilibrium)  
**Computational companion:** [Market power screens and Cournot benchmarks](../../../projects/energy-economics/market-power-screens/README.md)

Electricity markets are unusually exposed to market power: demand is nearly inelastic in real time, output cannot be stored at scale, transmission limits split the market into smaller ones, and a uniform price paid to every cleared unit rewards any supplier that can move it. This assignment builds the standard tools for measuring that exposure and asks where each tool fails. All data are synthetic.

## Case: One node, five owners, eight units

Inelastic demand clears against a stepwise supply stack at a single uniform price. The offer cap is $1,000/MWh. Imports are zero and there are no network limits. Unless a question says otherwise, every unit offers at marginal cost.

| Unit | Owner | Marginal cost ($/MWh) | Capacity (MW) |
|---|---|---:|---:|
| A1 | A | 20 | 1,000 |
| B1 | B | 25 | 800 |
| C1 | C | 30 | 900 |
| A2 | A | 35 | 500 |
| D1 | D | 40 | 600 |
| B2 | B | 45 | 400 |
| E1 | E | 60 | 500 |
| A3 | A | 90 | 300 |

Two demand levels: **peak 4,000 MW** and **shoulder 3,000 MW**. "Profit" means short-run operating profit, (price − marginal cost) × output, summed over an owner's units. It excludes fixed costs, startup costs, contracts and side payments.

## Problem 1: Competitive benchmark

1. Clear the market at peak and shoulder demand with cost-based offers. Report the price, the marginal unit and each unit's output.
2. Report owner A's operating profit at each demand level.
3. Verify that every unit with marginal cost below the price runs at capacity and every unit above it is off.

## Problem 2: Structural screens

1. Compute owner capacity shares and the capacity HHI. Then compute the HHI on dispatched output at peak. Explain why the two differ and which is more relevant to price-setting ability in a given hour.
2. Define the residual supply index for owner *i* as RSI*ᵢ* = (total capacity − capacity of *i*) / demand. Compute it for every owner at both demand levels.
3. An owner is **pivotal** when demand cannot be met without it (RSI*ᵢ* < 1). Which owners are pivotal at peak? At shoulder?
4. At shoulder demand no single owner is pivotal. Are the two largest owners **jointly** pivotal? Explain why a test that groups suppliers can flag conditions that single-supplier tests miss, and what it assumes about how those suppliers behave.
5. Explain why a concentration index can be low while a supplier is pivotal, and high while no supplier is. Construct a two-line example of each.

## Problem 3: Withholding incentives

Owner A considers four strategies at **peak** demand:

- (a) offer all units at cost;
- (b) **physical withholding:** declare A2 unavailable;
- (c) **economic withholding:** offer A2 at $59/MWh, other units at cost;
- (d) offer all of A's units at the $1,000 cap.

1. For each strategy, find the clearing price, A's output and A's profit.
2. In (c), trace A's profit as A2's offer rises from $35 to $60. Show that it is flat while A2 stays ahead of B2 in the stack, dips when A2 first falls behind B2, then rises with the offer up to $60. Explain what happens once A2's offer exceeds $60.
3. In (d), explain why A still sells output at the cap. How much does it sell, and from which unit?
4. Repeat strategies (a), (b) and (d) at **shoulder** demand. Show that physical withholding is still profitable for A even though A is not pivotal, and that (d) is not.
5. From parts 1–4, state precisely what a pivotal-supplier test measures. Is it a test of the *incentive* to withhold, the *ability* to set any price, or something else?

## Problem 4: Mitigation design

Consider a stylized rule: if an owner is pivotal in an interval, replace its offers with cost-based reference offers before clearing.

1. Apply the rule to strategy (d) at peak and at shoulder. Report the price and A's profit in each case.
2. The rule does nothing about strategy (c) at shoulder demand. Is that a defect? Argue both sides, with reference to scarcity pricing and the missing-money problem from the market-design sequence.
3. Contrast a structural trigger (pivotal tests) with a **conduct-and-impact** trigger (an offer exceeds a reference level by a threshold *and* moves the price by a threshold). Give one case where each catches behavior the other misses.
4. Mitigation needs a reference level. List three ways to set one and the error each is exposed to (for example, opportunity cost for an energy-limited unit).
5. Explain how mitigation interacts with investment incentives for the peaking unit E1.

## Problem 5: Cournot competition and the Lerner index

Pivotal tests describe single hours. A longer-horizon view treats suppliers as choosing quantities. Two firms face linear inverse demand P = 100 − 0.01 Q ($/MWh, Q in MW) with constant marginal costs c₁ = 10 and c₂ = 25 and no capacity limits.

1. Derive each firm's best-response function and solve for the Cournot-Nash equilibrium quantities and price.
2. Compute each firm's Lerner index L*ᵢ* = (P − c*ᵢ*) / P and the absolute price elasticity of demand at the equilibrium. Show that L*ᵢ* = s*ᵢ* / ε, where s*ᵢ* is the market share.
3. Show that the share-weighted Lerner index equals HHI / ε (with HHI as a fraction). What does this identity justify, and what does it not justify, about using HHI as a screen?
4. Compute consumer surplus, producer surplus and deadweight loss against the efficient benchmark (price equal to the lower marginal cost). Decompose the deadweight loss into production inefficiency (output from the higher-cost firm) and allocative loss (too little total output).
5. Firm 1 has sold 1,500 MW forward at a fixed price, so only its uncontracted output is exposed to the spot price. Write firm 1's first-order condition, re-solve the equilibrium, and explain why the price falls. Relate the result to Allaz and Vila (1993) and to Bushnell, Mansur and Saravia (2008).
6. Short-run electricity demand is close to perfectly inelastic. What does the Cournot model with ε near 0.8 represent here, and what would happen to the formula L*ᵢ* = s*ᵢ* / ε as ε approaches zero? Why does the offer cap matter?

## Problem 6: Market monitoring in practice

1. Locate the most recent annual State of the Market report from PJM's independent market monitor (Monitoring Analytics). Record its title, period covered, publication date and access date.
2. Find how the report measures structural market power in the energy market (for example, HHI by market segment and the results of pivotal-supplier tests in constrained areas). Report two figures exactly as published, with page or section references.
3. Find the governing PJM tariff or manual language for the three-pivotal-supplier test used in local market power mitigation. Record the document, section, version and effective date. Do not rely on a secondary summary.
4. Compare the actual test with the generic k-supplier screen in Problem 2. List every difference in how supply, demand, and supplier groups are defined.
5. Identify one limitation the report itself states about its measures.

## Problem 7: Computational extension

Use the companion lab to:

1. reproduce every number in Problems 1–5;
2. sweep demand from 2,000 MW to 5,000 MW and plot A's profit under strategies (a), (b) and (d), marking where A becomes pivotal;
3. add a sixth owner with 400 MW at $50/MWh and report how the RSI, pivotal set, and the profit of strategy (d) change at peak;
4. explain one result that surprised you and trace it to the stack.

## Submission

Submit the clearing tables, the structural screen table, the withholding profit table at both demand levels, the Cournot derivation and welfare decomposition, the source register for Problem 6, and a 600–900 word memo on what pivotal tests, concentration indices and conduct-and-impact tests each can and cannot detect. State the model's omissions.

## Evaluation

Clearing and structural screens (15%), withholding analysis (20%), mitigation design (15%), Cournot derivation and welfare (20%), primary-source monitoring exercise (15%), computational extension and memo (15%).

## References

- Stoft, Steven. *Power System Economics: Designing Markets for Electricity*. Wiley-IEEE Press, 2002. Read the part on market power.
- Borenstein, Severin, James B. Bushnell, and Frank A. Wolak. "Measuring Market Inefficiencies in California's Restructured Wholesale Electricity Market." *American Economic Review* 92, no. 5 (2002): 1376–1405.
- Wolfram, Catherine D. "Measuring Duopoly Power in the British Electricity Spot Market." *American Economic Review* 89, no. 4 (1999): 805–826.
- Allaz, Blaise, and Jean-Luc Vila. "Cournot Competition, Forward Markets and Efficiency." *Journal of Economic Theory* 59, no. 1 (1993): 1–16.
- Bushnell, James B., Erin T. Mansur, and Celeste Saravia. "Vertical Arrangements, Market Structure, and Competition: An Analysis of Restructured US Electricity Markets." *American Economic Review* 98, no. 1 (2008): 237–266.
- Monitoring Analytics, [PJM State of the Market reports](https://www.monitoringanalytics.com/reports/PJM_State_of_the_Market/).
