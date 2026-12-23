# Computational Lab: Transmission Expansion Benefits and Cost Allocation

**Course:** Y2-04 Electricity Market Design and Optimization, Problem Set 7  
**Model:** Two-zone least-cost dispatch with a transfer limit over four operating blocks; settlement by zone; surplus decomposition; benefit-cost screening across scenarios; four cost allocation rules  
**Data:** Fully synthetic: an exporting West zone with wind and coal, an importing East zone with gas, 8,760 hours in four blocks  
**Dependencies:** Python 3.10+, standard library only

## Objective

Separate what a transmission upgrade is worth to society from who gains and who loses. The lab doubles a congested tie from 300 MW to 600 MW, measures the reduction in production and outage cost, splits the change in surplus among load, generators and congestion rent in each zone, tests the benefit-cost ratio under fuel, wind and load scenarios, and compares how four allocation rules would charge the upgrade's annual revenue requirement.

## Run

```bash
python transmission_planning.py
python transmission_planning.py --output-json /tmp/transmission.json
python run_example.py            # writes outputs/default_case.json
python -m unittest discover -s . -p "test_*.py" -v
```

Importable functions: `clear_block`, `settle`, `annual_outcomes`, `benefits`, `allocate`, `allocations`, `net_position`, `scenario_case`.

## Model

Each block clears by merit order. If the single-market solution needs more transfer than the tie allows, the flow is fixed at the limit and each zone clears its own residual load, so prices separate. A zone that cannot serve its load is priced at an administrative **shortage price** ($2,000/MWh) for settlement, while the unserved energy is valued at **VOLL** ($10,000/MWh) in the societal cost. If the exporting zone cannot supply the full export, the flow is reduced to what it can supply.

**Settlement.** Load pays its zone price on served load; generators are paid their zone price; congestion rent is flow × (East price − West price). With inelastic load,

> societal benefit = Σ load-payment savings + avoided outage cost + Σ change in generator rent + change in congestion rent,

which the tests check for every scenario.

**Allocation rules.** Applied to the upgrade's $35 million/year revenue requirement:

| Rule | Shares |
|---|---|
| Load-ratio share | Annual energy by zone |
| Beneficiary pays | Positive load-payment savings by zone |
| Flow based | Share of the added flow serving each zone's load (all East in a two-zone radial system) |
| Hybrid | 50% load-ratio share, 50% flow based |

These are stylized versions for teaching. They are not any RTO's tariff formula; Problem 6 of the problem set asks for PJM's.

## Default case

| Quantity | Value |
|---|---:|
| Annual production cost, 300 MW / 600 MW tie | $359.2 million / $317.5 million |
| Unserved energy, 300 MW tie (stress block) | 600 MWh |
| Societal benefit (production cost + avoided outage) | $41.7 + $6.0 = $47.7 million/year |
| Benefit-cost ratio at $35 million/year | 1.36 |
| Congested hours, before / after | 8,760 / 3,610 |
| Load-payment change, West / East | +$27.3 million / −$197.9 million |
| Generator rent change, West / East | +$77.5 million / −$153.7 million |
| Congestion rent change | −$52.7 million |
| Benefit-cost ratio by scenario | Base 1.36, low gas 0.52, high gas 2.48, wind growth 1.81, load growth 1.66 |

## Limitations

A two-zone radial model has no loop flow: every MW of transfer uses the one tie, so flow-based allocation is trivial and the network cannot show the parallel-path effects that dominate real planning (see the three-bus DC-OPF lab). The model also omits N-1 and other reliability criteria, losses, reactive power and voltage limits, unit commitment, chronological operation and storage, multi-year build-out and discounting, the load and generation response to lower prices, and the rights (FTRs, ARRs) that return congestion rent to load. Its numbers must not be represented as the benefits or cost allocation of any real project.
