# Computational Lab: AC Feasibility of a DC-OPF Dispatch

**Course:** Y2-04 Electricity Market Design and Optimization, Problem Set 8  
**Model:** Newton-Raphson AC power flow on Problem Set 2's three-bus network, with series resistance and lagging power-factor loads; MVA branch loading; marginal loss factors; one-dimensional redispatch to restore MVA feasibility  
**Data:** Synthetic; the network, offers and loads of Problem Set 2 plus r = x / 10 and a 0.95 load power factor  
**Dependencies:** Python 3.10+, standard library only

## Objective

Take the dispatch that the lossless DC-OPF of Problem Set 2 calls optimal and check it against the AC power flow equations. The lab reports the losses the DC model ignores, the apparent-power loading of each branch against a 60 MVA rating, bus voltages and generator reactive output, and marginal loss factors. It then finds the cheapest redispatch that keeps every branch within its rating and prices the DC model's error.

## Run

```bash
python ac_check.py
python ac_check.py --output-json /tmp/ac-check.json
python run_example.py            # writes outputs/default_case.json
python -m unittest discover -s . -p "test_*.py" -v
```

Importable functions: `ybus`, `ac_power_flow`, `dc_flows`, `marginal_loss_factors`, `redispatch_for_mva`.

## Model

| Branch | r (pu) | x (pu) | Rating |
|---|---:|---:|---:|
| 1–2 | 0.010 | 0.10 | 60 MVA |
| 1–3 | 0.020 | 0.20 | 60 MVA |
| 2–3 | 0.010 | 0.10 | 60 MVA |

Base 100 MVA, no line charging. Bus 1 is the slack (G1, $20/MWh) at 1.0 pu. Bus 2 is a PV bus (G2, $50/MWh) held at 1.0 pu. Bus 3 is a PQ bus when G3 is off. Loads are 100 MW at buses 2 and 3 at 0.95 power factor (32.9 MVAr each). The Newton solver uses a finite-difference Jacobian; it converges in four iterations here. Branch loading is the larger of the two terminal apparent powers.

The redispatch keeps G3 off and raises G2 until the most loaded branch is exactly at its rating. Because G1 is cheaper than G2 and the only binding branch is 1–2, the cheapest feasible point is the smallest such G2.

## Default case

| Quantity | DC-OPF (Problem Set 2) | AC at the same dispatch | AC-feasible redispatch |
|---|---:|---:|---:|
| G1 / G2 (MW) | 113.33 / 86.67 | 114.62 / 86.67 | 112.84 / 88.43 |
| Losses (MW) | 0 | 1.29 | 1.27 |
| Branch 1–2 loading | 60.0 MW (100%) | 61.35 MVA (102.2%) | 60.00 MVA (100%) |
| Bus 3 voltage | not modeled | 0.968 pu | 0.968 pu |
| G2 reactive output | not modeled | 69.3 MVAr | 69.0 MVAr |
| Cost ($/hour) | 6,600.00 | 6,625.81 | 6,678.16 |

Marginal loss factors (slack MW per MW of load): bus 2 1.0125, bus 3 1.0249. The redispatched point corresponds to a DC limit of 58.68 MW on branch 1–2 (58.68 is 97.8% of the rating); at unity power factor the equivalent DC limit is 59.08 MW.

## Limitations

Three buses, balanced positive sequence, no line charging, no transformer taps or shunts, no generator reactive limits enforced (Problem Set 8 asks what happens when G2's 100 MVA rating binds), no contingencies, and a one-variable redispatch instead of a full AC-OPF. It shows the kinds of error a DC model makes, not their size on a real network.
