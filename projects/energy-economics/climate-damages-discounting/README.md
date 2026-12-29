# Computational Lab: Climate Damages, Discounting, and the Social Cost of Carbon

**Course:** Y3-01 Climate Economics and Policy Evaluation, Problem Set 1  
**Model:** Pigouvian tax for a flow pollutant with linear marginal benefit and damage; exact present value of one ton added to a decaying stock; present value of one ton of CO2 under a stated multi-box decay path, constant and Ramsey discount rates, and an uncertain constant rate  
**Data:** Fully synthetic. The decay boxes, damage level and growth rate are invented for teaching and are not calibrated to any published estimate  
**Dependencies:** Python 3.10+, standard library only

## Objective

Show where a social cost of carbon comes from and which assumptions drive it: how long a ton stays airborne, how fast damages per ton grow, which discount rate applies, how far out the sum runs, and what happens when the discount rate itself is uncertain. The lab reports each of these as a number that a learner can reproduce by hand or with a spreadsheet.

## Run

```bash
python climate_damages.py
python climate_damages.py --output-json /tmp/ps1.json
python -m unittest discover -s . -p "test_*.py" -v
```

Importable functions: `pigouvian_flow`, `flow_outcome_at_tax`, `stock_scc`, `stock_scc_continuous`, `airborne_fraction`, `pv_damages`, `pv_damages_sum`, `share_beyond`, `ramsey_rate`, `certainty_equivalent_rate`, `pv_damages_uncertain_rate`, `run_case`.

## Model

**Flow pollutant.** Marginal benefit of emissions MB(E) = a − bE and marginal damage MD(E) = dE. The optimum sets MB = MD, so E* = a/(b + d), and the Pigouvian tax is t* = MD(E*). With no policy, emissions are a/b.

**Stock pollutant.** A ton emitted in year 0 adds one unit to a stock from year 1, and the stock decays at rate δ per year. If damage per unit of stock is m(1 + g)^t in year t, the present value at rate r is exactly

> SCC = m(1 + g) / (r − g + δ(1 + g)),

finite when (1 + g)(1 − δ) < 1 + r. With g = 0 this is m/(r + δ), and its continuous-time counterpart is m/(r + δ − g).

**CO2 decay path.** The share of a ton still airborne after t years is f(t) = Σ a_i exp(−t/τ_i), with a permanent box (τ = ∞). The default boxes are shares 0.2 (permanent), 0.3 (τ = 300 years), 0.3 (τ = 40) and 0.2 (τ = 5). Published impulse-response functions have this multi-exponential form, but these values are synthetic. Damages in year t are m0(1 + g)^t f(t) with m0 = $1.50 per airborne ton per year and g = 1.5%. Because each box is geometric, the PV over years 1 to H has a closed form, which the tests check against a year-by-year sum.

**Discounting.** Constant rates of 1.5% to 5%; the Ramsey rule r = ρ + ηg (the usual approximation, not the exact discrete form); and an uncertain constant rate, where the expected discount factor E[(1 + r)^−t] defines a certainty-equivalent rate that falls toward the lowest possible rate as t grows.

## Default case

| Quantity | Value |
|---|---:|
| Flow pollutant: emissions without policy / at the optimum | 300 / 200 Mt |
| Pigouvian tax; deadweight loss of no policy | $40/t; $3,000 million |
| Tax set at average instead of marginal damage | $20/t; 250 Mt; $750 million loss |
| Stock pollutant (m = $2, δ = 1%, r = 3%): g = 0 / g = 1% | $50.00 / $67.11 per ton |
| Airborne share after 1, 10, 50, 100, 300 years | 0.955, 0.751, 0.540, 0.440, 0.311 |
| PV over 300 years at 1.5%, 2%, 2.5%, 3%, 5% | $194.32, $112.85, $76.20, $57.08, $29.12 |
| Share of that PV from years 101 to 300 | 55.8%, 38.4%, 24.5%, 15.1%, 2.1% |
| Certainty-equivalent rate, 1% or 5% with equal odds, at year 1 / 100 / 300 | 2.96% / 1.68% / 1.23% |
| PV with that uncertain rate / at the 3% mean rate | $216.62 / $57.08 |

## Limitations

The model has one gas, no temperature or climate-system lag between concentration and damage, damages linear in the airborne stock, a single damage growth rate, no population or regional detail, no equity weighting, and a hard 300-year horizon. Real estimates, including the U.S. EPA's 2023 report, couple a socioeconomic projection, a climate model and several damage functions, and discount with a stochastic Ramsey rule. The numbers here show how the parts interact; they must not be quoted as an estimate of the social cost of carbon.
