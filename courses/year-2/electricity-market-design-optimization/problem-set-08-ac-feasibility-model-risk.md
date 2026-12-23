# Problem Set 8: AC Feasibility, Losses, and Model Risk

**Level:** Advanced graduate  
**Suggested effort:** 4–5 hours  
**Prerequisites:** Y2-04 Problem Set 2, Y1-01 AC power flow, and the [AC power flow by Newton-Raphson](../../../projects/power-systems/ac-power-flow-newton/README.md) lab  
**Computational companion:** [AC feasibility of a DC-OPF dispatch](../../../projects/power-systems/ac-feasibility-of-dc-opf/README.md)

Problem Set 2 found the least-cost dispatch of a three-bus network under the DC approximation. Markets clear on linearized models too, and then check the result against AC physics. This assignment does that check on the same network and asks what the DC answer got wrong, by how much, and when the error matters. It ends with a model-risk memo, the stage 3 deliverable of this course.

## Case

Problem Set 2's triangle, offers and loads, with two changes. Each branch has series resistance r = x / 10 (0.010, 0.020 and 0.010 pu for branches 1–2, 1–3 and 2–3), and both 100 MW loads draw reactive power at 0.95 lagging power factor. Branch ratings of 60 are now in **MVA**. Bus 1 is the slack at 1.0 pu, bus 2 is a voltage-controlled (PV) bus at 1.0 pu, and bus 3 is a load (PQ) bus while G3 is off. Base 100 MVA, no line charging.

The DC-OPF dispatch from Problem Set 2 is G1 = 113.33 MW, G2 = 86.67 MW, G3 = 0, at $6,600/hour, with branch 1–2 binding at 60 MW.

## Problem 1: What the DC approximation drops

1. Write the AC real and reactive power flow on branch i–j in polar form. State the three assumptions that reduce the real power flow to the DC expression of Problem Set 2.
2. For each assumption, say which physical effect it removes (losses, reactive flow, voltage variation, angle nonlinearity) and how it could make a DC-feasible dispatch AC-infeasible.
3. Rerun the AC model with r = 0 and unity power factor. Compare branch flows with the DC flows and explain why the remaining difference is so small.

## Problem 2: The DC dispatch in AC

1. Solve the AC power flow at the DC-OPF dispatch. Report bus voltages and angles, each generator's MW and MVAr, total losses, and each branch's MW, MVAr and MVA loading.
2. Which branch exceeds its rating, and by how much? Decompose the excess into a real-power part and a reactive-power part.
3. Where do the losses come from in the dispatch, and why does the slack generator pick them up? Report the production cost at the AC solution and the difference from the DC cost.
4. G2 holds bus 2 at 1.0 pu. Report its reactive output and its apparent power. If G2 is rated 100 MVA, is the dispatch feasible? Explain what happens to bus 2 and bus 3 voltages when G2 reaches its reactive limit and bus 2 becomes a PQ bus.

## Problem 3: Losses and prices

1. Compute marginal loss factors at buses 2 and 3 as the change in slack output per MW of added load. Explain why bus 3's factor is larger.
2. Convert the factors into a loss-adjusted marginal cost at each bus, using G1's offer as the marginal energy cost. Compare with the DC LMPs from Problem Set 2 ($50 at bus 2, $40 at bus 3), and explain why the two sets of numbers answer different questions.
3. An LMP can be split into an energy component, a congestion component and a loss component. Explain why the loss component depends on the choice of reference bus while the LMP differences between buses do not.
4. Total payments under marginal-loss pricing exceed the cost of losses. Explain why, using the fact that losses grow with the square of current.

## Problem 4: Restoring feasibility

1. Find the cheapest redispatch, with G3 off, that keeps every branch within 60 MVA. Report G1, G2, the branch loadings and the cost.
2. Split the total cost difference between the DC-OPF and the AC-feasible point into a losses part and a redispatch part.
3. Find the DC limit on branch 1–2 that reproduces the AC-feasible dispatch. Express it as a percentage of the rating. Repeat at unity power factor.
4. Operators often run DC-based market models with derated limits or iterate between DC and AC solutions. Using part 3, explain why a fixed derate is fragile and what an iterative scheme must update each pass.

## Problem 5: Sensitivity

1. Rerun the AC check at load power factors of 1.0 and 0.90. Report losses, bus 3 voltage, G2 reactive output and maximum branch loading for each.
2. Which result is most sensitive to power factor, and why?
3. Name two network conditions under which the DC approximation is much worse than in this case, and one under which it is better.

## Problem 6: Model-risk memo

Write a memo of at most two pages for a reader deciding whether to rely on DC-OPF results (dispatch, LMPs, flows) for a market or planning decision. It must:

1. state the decision and the quantity the reader will use;
2. list what the DC model omits and, for each, the size of the error in this case with a number from Problems 2–5;
3. identify the conditions under which the errors would grow;
4. recommend checks (AC power flow at the solution, reactive capability, voltage limits, contingency analysis) and say which decisions should not rest on the DC result alone;
5. separate what this three-bus case shows from what it cannot show about a real network.

## Reading

- Wood, Wollenberg and Sheblé, *Power Generation, Operation, and Control*, the chapters on power flow and optimal power flow.
- Kirschen and Strbac, *Fundamentals of Power System Economics*, the chapter on transmission networks and electricity markets, for losses and nodal pricing.
- PJM's documentation of LMP components (system energy, congestion and loss). Record the document, version and date if you cite it.

## Deliverables

Answers to Problems 1–5 with the lab's output attached, and the memo.
