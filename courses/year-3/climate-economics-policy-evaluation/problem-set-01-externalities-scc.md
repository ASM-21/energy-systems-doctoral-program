# Problem Set 1: Externalities, Damages, and the Social Cost of Carbon

**Level:** Advanced graduate climate and environmental economics  
**Suggested effort:** 4 hours  
**Prerequisites:** Y1-02 energy economics (externalities, carbon pricing in dispatch); Y2-03 Problem Set 4 (discounting and present value); geometric series  
**Computational companion:** [Climate damages and discounting](../../../projects/energy-economics/climate-damages-discounting/README.md), `climate_damages.py`  
**Solutions:** [Worked solutions](problem-set-01-externalities-scc-solutions.md) for Problems 1 to 4; Problem 5 has no answer key

A carbon price is meant to equal the damage one more ton causes. For a pollutant that does harm only when it is emitted, that is a marginal damage at the optimum. For CO2, which stays in the atmosphere for centuries, it is a present value of a long damage stream, and the number depends on how long the ton stays airborne, how fast damages per ton grow, which discount rate applies, and how far out the sum runs. This problem set builds that number from its parts.

All inputs are **synthetic**. The decay boxes, damage level and growth rate are invented for teaching and are not calibrated to any published estimate. Do not quote the results as a social cost of carbon.

## Problem 1: A flow pollutant (by hand)

An industry's marginal benefit of emissions is MB(E) = 120 − 0.4E and the marginal damage is MD(E) = 0.2E, both in dollars per ton, with E in million tons (Mt).

1. Find emissions with no policy, the efficient level, and the Pigouvian tax.
2. Compute the deadweight loss of no policy in million dollars, as an area and as a difference in net benefit.
3. A regulator sets the tax at average damage at the efficient level, D(E*)/E*, instead of marginal damage. Find the tax, the resulting emissions, and the welfare loss against the optimum. Why is average damage the wrong target whenever marginal damage rises with E?
4. Show that with the efficient tax, the regulator does not need to know MB(E): firms reveal it. What does the regulator need to know, and what goes wrong if MD is uncertain? (Problem Set 2 returns to this.)

## Problem 2: A stock pollutant with constant decay

A ton emitted in year 0 adds one unit to a stock from year 1. The stock decays at δ per year, so (1 − δ)^(t−1) of the ton remains in year t. Damage per unit of stock is m(1 + g)^t in year t, discounted at r.

1. Write the present value of the ton's damages as a sum and show that it equals m(1 + g) / (r − g + δ(1 + g)). State the condition for it to be finite.
2. Evaluate it for m = $2, δ = 1%, r = 3% with g = 0 and with g = 1%. Compare each with the continuous-time formula m/(r + δ − g).
3. Explain why, in a steady state, the efficient tax on emissions of a stock pollutant is this present value rather than today's marginal damage.

## Problem 3: The present value of one ton of CO2

Use the lab's synthetic decay path, f(t) = 0.2 + 0.3 e^(−t/300) + 0.3 e^(−t/40) + 0.2 e^(−t/5), with damages m0(1 + g)^t f(t) per ton in year t, m0 = $1.50 and g = 1.5%, summed over years 1 to 300.

1. Report the airborne share after 1, 10, 50, 100 and 300 years. Which box dominates after a century?
2. Compute the present value at constant rates of 1.5%, 2%, 2.5%, 3% and 5%, and the share of each that comes from years 101 to 300.
3. Compute the infinite-horizon value where it exists. At which rate does the 300-year cut-off remove the most, and at which rate does the infinite sum diverge? Explain using the permanent box.
4. Split the 2% value into the contribution of each box. Which box supplies most of the damages that arrive after year 100?

## Problem 4: Ramsey discounting and an uncertain rate

1. With the Ramsey rule r = ρ + ηg, compute the 300-year present value for (ρ, η) = (0.5%, 1.0), (0.1%, 1.5) and (0.5%, 2.0), each at g = 1%, 1.5% and 2%, where g is both consumption growth and the growth of damages per ton.
2. Explain why, with η = 1, faster growth barely changes the value, while with η = 2 it lowers it. What is r − g in each case?
3. Suppose the constant rate is 1% or 5% with equal probability, and the uncertainty is never resolved. Compute the certainty-equivalent rate R(t), defined by (1 + R)^(−t) = E[(1 + r)^(−t)], at t = 1, 10, 50, 100, 200 and 300 years. Compare the present value under this uncertainty with the value at the 3% mean rate, and explain the gap.

## Problem 5: Reading the estimates (primary sources, no answer key)

Read U.S. EPA, *Report on the Social Cost of Greenhouse Gases* (November 2023), the methods chapters, and Nordhaus (2019), *American Economic Review* 109(6). Both are listed in the [course core materials](README.md#core-materials).

1. For each, describe in one paragraph the four modules (socioeconomics and emissions, climate, damages, discounting) and how they are linked. Where does each make the choices that Problems 3 and 4 isolate (decay, damage growth, rate, horizon)?
2. Identify the discounting approach each uses and the near-term rate or rates. Record the page or table.
3. In half a page, say what Executive Order 14154 and OMB memorandum M-25-27 (May 5, 2025) change about federal practice and what they do not change about the economics of a damage estimate. Before writing, check whether a later memorandum, rule or court decision has changed that status, and record what you found and the date you checked.

## Deliverables

A short report with Problems 1 and 2 worked by hand, the lab's JSON output (`python climate_damages.py --output-json ps1.json`) attached for Problems 3 and 4 with the tables they ask for, and the Problem 5 notes with page or table references and access dates.
