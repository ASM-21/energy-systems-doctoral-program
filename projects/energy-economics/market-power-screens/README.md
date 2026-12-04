# Computational Lab: Market Power Screens and Cournot Benchmarks

**Course:** Y2-04 Electricity Market Design and Optimization, Problem Set 5  
**Model:** Uniform-price stack clearing with strategic offers; structural screens; Cournot duopoly with forward contracts  
**Data:** Synthetic single-node case with five owners and eight units  
**Dependencies:** Python 3.10+, NumPy

## Objective

Show what each standard market power tool measures and where it fails. Concentration indices, residual supply and pivotal tests, withholding strategies and cost-based mitigation are run on the same stack, so the learner can see a non-pivotal owner profit from withholding and a pivotal owner set any price up to the cap. A Cournot benchmark connects the Lerner index to market share and elasticity and shows how forward contracts lower the equilibrium price.

## Run

```bash
python -m pip install -r requirements.txt
python market_power.py
python market_power.py --output-json /tmp/market-power.json
python -m unittest discover -s . -p "test_*.py" -v
```

The functions are importable for the Problem Set 5 extension (`clear_market`, `residual_supply_index`, `pivotal_owners`, `jointly_pivotal`, `cost_based_mitigation`, `withholding_scenarios`, `cournot`, `cournot_welfare`).

## Benchmark

Units (owner, cost $/MWh, MW): A1 (A, 20, 1,000), B1 (B, 25, 800), C1 (C, 30, 900), A2 (A, 35, 500), D1 (D, 40, 600), B2 (B, 45, 400), E1 (E, 60, 500), A3 (A, 90, 300). Offer cap $1,000/MWh. Peak demand 4,000 MW, shoulder 3,000 MW.

| Case | Peak price | A profit | Shoulder price | A profit |
|---|---:|---:|---:|---:|
| All offers at cost | $45 | $30,000 | $35 | $15,000 |
| Withhold A2 | $60 | $40,000 | $40 | $20,000 |
| Offer A2 at $59 | $59 | $46,200 | $40 | $20,000 |
| All A units at cap | $1,000 | $784,000 | $60 | $0 |
| All A at cap, pivotal-owner mitigation | $45 | $30,000 | $60 | $0 |

Capacity HHI is 2,440 and peak dispatch HHI is 2,762.5. A and B are pivotal at peak (RSI 0.80 and 0.95); no single owner is pivotal at shoulder, but the two largest are jointly pivotal.

Cournot benchmark: P = 100 − 0.01 Q, costs 10 and 25. Equilibrium q = (3,500, 2,000) MW, P = $45, Lerner (0.778, 0.444), elasticity 0.818, deadweight loss $91,250 (production inefficiency $30,000 plus allocative loss $61,250). With firm 1 holding a 1,500 MW forward position, q = (4,500, 1,500) and P = $40.

## Formulation and validation

Clearing sorts offers in ascending order (ties broken by marginal cost, then name), dispatches units to capacity until demand is met, and sets a uniform price at the marginal offer, or at the cap with a reported shortfall when supply runs out. Owner profit uses true marginal cost, not the offer. RSI for owner *i* is (total capacity − capacity of *i*) / demand. Mitigation replaces every pivotal owner's offers with cost before clearing. The Cournot model solves the linear first-order conditions for interior equilibria and rejects inputs that would give a negative quantity.

The 22 tests check both clearing benchmarks against hand solutions; capacity and merit-order consistency; shortage pricing; offer-cap validation; HHI and RSI values; that the RSI pivotal definition matches a shortfall when the owner is removed, across five demand levels; joint pivotality; every withholding and mitigation case; that A's profit is nondecreasing in A2's offer over the tested points and returns to the physical-withholding result once E1 undercuts; that mitigation leaves non-pivotal offers alone; the Cournot equilibrium, Lerner = share / elasticity and weighted Lerner = HHI / elasticity identities; no profitable unilateral deviation; the welfare decomposition; the forward-contract result; the symmetric n-firm price limit; and rejection of corner cases.

## Limitations

Single node, single hour, inelastic demand, no network constraints, no imports, no startup or no-load costs, no reserves, and no repeated interaction. Mitigation is a stylized structural rule, not any RTO's actual local market power mitigation procedure; PJM's three-pivotal-supplier test defines supply, demand and supplier groups differently, and Problem 6 of the problem set asks the learner to read the governing tariff and manual language. The Cournot model is a longer-horizon approximation with no capacity limits; it is not a model of real-time offers. All data are synthetic.

## Related curriculum

- [Y2-04 Problem Set 5: Market power, pivotal suppliers, and mitigation](../../../courses/year-2/electricity-market-design-optimization/problem-set-05-market-power-monitoring.md)
- [Y2-04 Problem Set 5 solution notes](../../../courses/year-2/electricity-market-design-optimization/problem-set-05-market-power-monitoring-solutions.md)
- [Merit-order dispatch](../merit-order-dispatch/README.md)
- [Market-design sequence](../market-design-sequence/README.md) (scarcity pricing and missing money)
