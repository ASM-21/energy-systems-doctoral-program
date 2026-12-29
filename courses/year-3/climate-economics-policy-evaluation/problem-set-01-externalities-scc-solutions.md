# Solution Notes: Externalities, Damages, and the Social Cost of Carbon

All inputs are synthetic. Every number in Problems 3 and 4 is printed by the [companion lab](../../../projects/energy-economics/climate-damages-discounting/README.md) (`python climate_damages.py`) and checked by its tests. Problems 1 and 2 are meant to be done by hand; the lab reproduces them. Problem 5 has no answer key.

## Problem 1: A flow pollutant

**1. Levels and tax.** With no policy, firms emit until MB = 0: 120 − 0.4E = 0, so **E = 300 Mt**. Efficiency sets MB = MD: 120 − 0.4E = 0.2E, so **E\* = 200 Mt**. The Pigouvian tax is marginal damage there: **t\* = 0.2 × 200 = $40/t**. Check: MB(200) = 120 − 80 = 40.

**2. Deadweight loss.** Between 200 and 300 Mt, each ton does more damage than it is worth. The gap MD − MB is 0 at 200 Mt and 60 − 0 = 60 at 300 Mt, and it is linear, so the loss is a triangle: ½ × 100 × 60 = **$3,000 million**. As a difference in net benefit, W(E) = 120E − 0.2E² − 0.1E²: W(200) = 24,000 − 12,000 = 12,000 and W(300) = 36,000 − 27,000 = 9,000, a difference of 3,000.

**3. Average-damage tax.** Total damage is D(E) = 0.1E², so average damage at E\* is 0.1 × 200 = **$20/t**, half of marginal damage. Firms emit until 120 − 0.4E = 20, so **E = 250 Mt**. The loss against the optimum is the triangle from 200 to 250 Mt: MD − MB at 250 is 50 − 20 = 30, so ½ × 50 × 30 = **$750 million**. When MD rises with E, the last ton does more harm than the average ton, so taxing the average undercharges the marginal decision. The two coincide only when damages are linear in E (constant MD).

**4. What the regulator needs.** Under a tax, each firm abates until its own marginal benefit of emitting equals the tax, so the regulator never needs MB. It needs MD at the efficient point, which depends on E\*, which depends on MB; with a constant MD (a small source relative to a global stock) it needs only that constant. If MD is uncertain the expected loss from a misset tax is a triangle whose size depends on the slopes of both curves, which is the starting point of Weitzman's prices versus quantities comparison in Problem Set 2.

## Problem 2: A stock pollutant with constant decay

**1. Present value.** PV = Σ_{t≥1} m(1 + g)^t (1 − δ)^(t−1) / (1 + r)^t. Factor out the first term, m(1 + g)/(1 + r), and the rest is a geometric series in y = (1 + g)(1 − δ)/(1 + r):

PV = [m(1 + g)/(1 + r)] × 1/(1 − y) = m(1 + g) / [(1 + r) − (1 + g)(1 − δ)] = **m(1 + g) / (r − g + δ(1 + g))**.

It is finite when y < 1, that is (1 + g)(1 − δ) < 1 + r: the ton's damages must shrink, in present value, faster than they grow.

**2. Numbers.** With g = 0: 2 / (0.03 + 0.01) = **$50.00**, the same as the continuous formula 2/0.04. With g = 1%: 2 × 1.01 / (0.03 − 0.01 + 0.0101) = 2.02/0.0301 = **$67.11**; the continuous formula gives 2/0.03 = $66.67. The discrete-time version is higher because damages in year t grow over t full years before they are counted.

**3. Why the tax is a present value.** An emission today raises damages in every future year in which part of it remains. A tax equal to today's marginal damage charges only the first year. In a steady state, where the stock, damages per unit and the rate are constant, the efficient tax internalizes the whole stream, which is the present value computed above. Out of steady state, the efficient tax path follows the PV of marginal damages along the efficient stock path.

## Problem 3: The present value of one ton of CO2

**1. Airborne share.** f(1) = 0.955, f(10) = 0.751, f(50) = 0.540, f(100) = 0.440, f(300) = 0.311. The 5-year box is gone in two decades and the 40-year box mostly gone by year 100 (0.3 × e^(−2.5) = 0.025), so after a century the permanent box (0.2) and the 300-year box (0.3 × e^(−1/3) = 0.215) hold almost everything.

**2. Present value over 300 years.** For a check by hand, year 1 alone contributes 1.50 × 1.015 × 0.955 / 1.02 = $1.43 at 2%.

| Rate | PV years 1 to 100 | PV years 1 to 300 | Share from years 101 to 300 |
|---:|---:|---:|---:|
| 1.5% | $85.88 | $194.32 | 55.8% |
| 2.0% | $69.56 | $112.85 | 38.4% |
| 2.5% | $57.51 | $76.20 | 24.5% |
| 3.0% | $48.46 | $57.08 | 15.1% |
| 5.0% | $28.52 | $29.12 | 2.1% |

Moving from 5% to 2% almost quadruples the value; most of the increase comes from damages after year 100, which barely count at 5% and supply more than a third of the total at 2%.

**3. Infinite horizon.** Each box contributes a_i x_i / (1 − x_i) with x_i = q_i(1 + g)/(1 + r) and q_i = e^(−1/τ_i). The infinite sums are $131.38 at 2%, $78.47 at 2.5%, $57.44 at 3% and $29.12 at 5%. The 300-year cut-off removes **14.1%** of the infinite value at 2%, 2.9% at 2.5%, 0.6% at 3% and nothing visible at 5%. At **1.5%** the infinite sum diverges: for the permanent box q = 1, so x = 1.015/1.015 = 1, and every year adds the same 0.2 × $1.50 = $0.30 in present value forever. The horizon is then a modeling choice that sets the answer, not an approximation, which is why a rate at or below the growth of damages needs a stated justification.

**4. By box at 2%.**

| Box | PV years 1 to 300 | PV from years 101 to 300 | Share of the late damages |
|---|---:|---:|---:|
| Permanent, 0.2 | $46.96 | $23.31 | 53.8% |
| τ = 300 years, 0.3 | $49.76 | $19.24 | 44.4% |
| τ = 40 years, 0.3 | $14.82 | $0.74 | 1.7% |
| τ = 5 years, 0.2 | $1.32 | $0.00 | 0.0% |
| **Total** | **$112.85** | **$43.30** | |

The two slow boxes supply 98% of the damages after year 100, and the permanent box alone supplies more than half. That is why the long-run behavior of the carbon cycle and the discount rate interact so strongly.

## Problem 4: Ramsey discounting and an uncertain rate

**1. Ramsey values (300 years).**

| (ρ, η) | g = 1% | g = 1.5% | g = 2% |
|---|---:|---:|---:|
| (0.5%, 1.0): r = 1.5%, 2.0%, 2.5% | $112.60 | $112.85 | $113.11 |
| (0.1%, 1.5): r = 1.6%, 2.35%, 3.1% | $102.98 | $84.63 | $71.67 |
| (0.5%, 2.0): r = 2.5%, 3.5%, 4.5% | $56.87 | $45.74 | $38.45 |

**2. Why η matters.** Damages per ton grow at g and are discounted at ρ + ηg, so what drives the long tail is r − g = ρ + (η − 1)g. With η = 1, r − g = ρ = 0.5% whatever g is: faster growth raises damages and the discount rate by the same amount, and the value moves by less than 0.5% across the three growth rates (the small change comes from (1 + g)/(1 + r) not being exactly 1 − (r − g)). With η = 1.5, r − g = 0.1% + 0.5g, and with η = 2, r − g = 0.5% + g, so in both cases faster growth lowers the value: a richer future values an extra dollar of damage less, and with η > 1 that effect outweighs the faster growth of damages.

**3. Uncertain rate.** The certainty-equivalent rate is

| Year | 1 | 10 | 50 | 100 | 200 | 300 |
|---|---:|---:|---:|---:|---:|---:|
| R(t) | 2.96% | 2.79% | 2.14% | 1.68% | 1.35% | 1.23% |

It starts just below the 3% mean (because the expected discount factor of a single year is already slightly above 1/1.03) and falls toward 1%, because at long horizons the 5% path's discount factor is negligible and the expected factor is about half the 1% path's. The present value under this uncertainty is **$216.62**, the average of $404.12 at 1% and $29.12 at 5%, against **$57.08** at the 3% mean rate. Averaging discount factors rather than rates is the correct expectation (by Jensen's inequality the expected factor exceeds the factor at the mean rate), and at a 300-year horizon it nearly quadruples the value.

## Problem 5

No answer key. A strong answer cites page or table numbers, keeps the two documents' choices separate from this problem set's synthetic inputs, states the federal status as of a recorded access date, and does not treat either estimate as a number this lab reproduces.
