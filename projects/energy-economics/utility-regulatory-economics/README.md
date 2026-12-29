# Utility Regulatory Economics: Cost Allocation, Incentives, and Investment

**Status:** Reproducible synthetic teaching model  
**Course connection:** Y2-03 Infrastructure Economics and Utility Investment, Problem Sets 1–4 and 6, and the final synthesis  
**Dependencies:** Python 3.10+; standard library only

## Research question

How do class cost allocation, tariff billing determinants, regulatory lag, savings-sharing mechanisms, and capital-budgeting assumptions change the distribution and timing of utility costs and benefits?

This project provides small, transparent functions for the calculations in Y2-03. It is intended to make assumptions visible and results reproducible, not to automate an actual rate case.

## Model components

- **Cost allocation:** allocates separate customer-, demand-, and energy-related pools using their stated class determinants; checks pool reconciliation.
- **Rate design:** compares volumetric-only, fixed-plus-volumetric, and three-part rates, with aggregate revenue-reconciliation checks.
- **Representative bills:** separates fixed, demand, and energy components.
- **Regulatory incentive comparison:** compares a fixed operating-cost allowance, a stylized annual cost reset, and an earnings-sharing allocation.
- **Capital budgeting:** calculates annuity factors, NPV, and scenario-weighted NPV when a discrete benefit state is assumed to persist over the modeled horizon.

### Extensions for Problem Set 6

- **Alternative cost allocators** (`cost_allocators.py`): computes class energy, average demand, non-coincident peak (NCP), and demand at the system peak hours (1CP, 4CP, 12CP) from hourly class loads; builds demand allocators for 1CP, 4CP, 12CP, NCP, and average and excess (A&E); classifies distribution plant into customer and demand components by the minimum-system and zero-intercept methods; and allocates any set of pools with share sets that must each sum to one.
- **Class bill distributions** (`bill_distributions.py`): draws a seeded synthetic customer sample (lognormal annual kWh, uniform load factor), calibrates an energy rate so the sample recovers a class revenue target, and reports percentiles of dollar and percent bill changes, the share of customers whose bill rises, the share rising by more than a threshold, the share rising in each usage quintile, and the break-even usage between two fixed-plus-energy tariffs.
- **Investment deferral real option** (`investment_deferral.py`): a lumpy upgrade with a level annual carrying cost competes with a per-MW overload cost while peak load follows a recombining binomial lattice. Backward induction gives the exact optimal build-or-wait policy; the same policy is evaluated by exact recursion, by enumeration of every path (short horizons), and by seeded Monte Carlo. It also evaluates constant load triggers and a fixed build date planned on the expected-growth path, so the value of flexibility can be separated from the value of timing under certainty.
- **Problem Set 6 case** (`ps6_case.py`): a synthetic three-class system (residential, small commercial, large power) with a $300 million distribution revenue requirement in four functional pools, a synthetic line-transformer inventory, a 5,000-customer synthetic residential sample, and a synthetic 50 MW substation deferral case. It prints every number used in the Problem Set 6 solutions.

## Run

From this directory:

```bash
python -m unittest discover -s . -p "test_*.py" -v
python utility_regulation.py
python utility_regulation.py --output-json /tmp/utility-regulation-example.json
python ps6_case.py --output-json /tmp/ps6-case.json
```

`ps6_case.py` runs in about a second. Its Monte Carlo uses seed 2603 and 20,000 paths; changing either changes only the Monte Carlo rows, not the exact lattice results.

No third-party package is required.

## Validation

The tests check:
- pool-level and class-level cost reconciliation;
- aggregate revenue recovery under all three tariff designs for the stipulated $100 million;
- a representative residential bill against the hand calculation;
- the three-year savings-sharing example;
- annuity factors, base-case NPV, scenario NPVs, and expected NPV;
- rejection of invalid determinants, negative cost inputs, malformed sharing fractions, invalid discount rates, and probabilities that do not sum to one;
- class demand determinants against a brute-force recomputation from the hourly loads, every demand allocator summing to one, the average-and-excess formula and its special cases, and every allocator/classification pair reconciling to the revenue requirement;
- minimum-system classification by hand, zero-intercept recovery of an exact linear cost curve, and agreement with an ordinary regression on the inventory expanded to one row per unit;
- calibrated tariffs recovering the revenue target exactly, percentiles against `statistics.quantiles`, the share of rising bills against a direct count, and identical samples from the same seed;
- the lattice optimum against the best of every node-by-node policy on a short horizon, the backward recursion against full path enumeration, zero flexibility value when load is certain, and Monte Carlo estimates within a few standard errors of the exact value;
- the Problem Set 6 case: reconciliation of all 15 allocator/classification cells to $300 million, revenue neutrality of the redesigned tariffs, and reproducibility.

## Interpretation and limitations

The code does not implement:
- a jurisdiction-specific functionalization/classification/allocation study;
- rate-base accounting, income-tax normalization, deferred taxes, CWIP, or revenue requirement construction;
- tariff riders, time-of-use schedules, minimum bills, ratchets, losses, billing determinants, or class migration;
- metered customer-level load data or affordability analysis (the bill-distribution extension uses a synthetic sample of annual usage only);
- prudence review, used-and-useful determinations, formula-rate protocols, or legal authority;
- a utility's actual income statement, capital structure, tax position, or regulatory lag;
- risk-adjusted discount rates, correlated uncertainties, or a deferral model with more than one source of uncertainty.

The Problem Set 6 extensions add their own limits. The hourly class loads are smooth synthetic shapes, so peak coincidence is cleaner than in metered data. The bill sample has no seasonal usage, no time-of-use, no low-income rate, and no correlation between usage and load factor. The deferral model has one uncertain driver (peak load), a stylized linear overload cost that stands in for operational measures and reliability risk, a recombining lattice with constant up and down factors, and a finite study horizon at which both overload costs and carrying costs stop; it does not price construction lead time, cost escalation, or non-wires alternatives.

The incentive function is a deliberately narrow operating-cost illustration. Its annual-reset case assumes a full contemporaneous reset to actual prudent operating cost; actual rate proceedings use test years, forecasts, adjustments, review, and procedural lag. The capital-budgeting model assumes level end-of-year net benefits. Its scenario-weighted function assumes a single state persists across all years; it is not a Monte Carlo model or a complete risk analysis.

A shadow value, allocated cost, rate, or NPV is conditional on the model's assumptions. None should be presented as an actual utility tariff, approved cost responsibility, customer bill forecast, or regulatory finding.

## Suggested extensions

1. Add a class-specific rate-design engine using customer-level synthetic load shapes and compare class revenue reconciliation.
2. Add revenue decoupling separately from cost trackers and quantify how sales-volume deviations affect collections.
3. Add a multi-year rate plan with an inflation factor, productivity offset, and efficiency carryover.
4. Add a second source of uncertainty (construction cost or a DER adoption path) to the deferral lattice and a staged or non-wires option.
5. Compare project NPV with bill impacts and distributional incidence without treating transfers as net societal benefits.

## Related curriculum

- [Y2-03 course guide](../../../courses/year-2/infrastructure-economics-utility-investment/README.md)
- [PS1: Revenue requirement, rate base, and WACC](../../../courses/year-2/infrastructure-economics-utility-investment/problem-set-01-revenue-requirement.md)
- [PS2: Cost allocation and rate design](../../../courses/year-2/infrastructure-economics-utility-investment/problem-set-02-cost-allocation-rate-design.md)
- [PS3: Regulatory lag and incentives](../../../courses/year-2/infrastructure-economics-utility-investment/problem-set-03-regulatory-lag-incentives.md)
- [PS4: Capital budgeting under uncertainty](../../../courses/year-2/infrastructure-economics-utility-investment/problem-set-04-capital-budgeting-uncertainty.md)
- [PS5: Pennsylvania distribution investment case](../../../courses/year-2/infrastructure-economics-utility-investment/problem-set-05-pennsylvania-distribution-investment-case.md)
- [PS6: Allocator choice, bill distributions, and investment deferral](../../../courses/year-2/infrastructure-economics-utility-investment/problem-set-06-allocators-bills-deferral.md)
- [Final synthesis specification](../../../courses/year-2/infrastructure-economics-utility-investment/final-synthesis-specification.md)
