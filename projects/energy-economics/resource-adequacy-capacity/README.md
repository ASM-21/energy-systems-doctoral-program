# Computational Lab: Resource Adequacy, Accreditation, and Capacity Markets

**Course:** Y2-04 Electricity Market Design and Optimization, Problem Set 6  
**Model:** Exact capacity outage probability table; hourly LOLP, LOLH, day-based LOLE and EUE; load-carrying ELCC; reliability optimum; stylized capacity demand curve  
**Data:** Fully synthetic: an 18-unit, 1,250 MW fleet, a deterministic 8,760-hour load profile with a 1,000 MW peak at hour 17, and a deterministic solar profile  
**Dependencies:** Python 3.10+, standard library only

## Objective

Connect the probability of a shortage to the quantity a capacity market buys. The lab computes the reliability of a synthetic fleet, the capacity needed to meet a one-day-in-ten-years standard, the cost-minimizing amount of capacity for a given value of lost load, how much firm capacity a lumpy thermal unit and successive solar tranches are worth, and how a downward-sloping capacity demand curve prices a shortfall.

## Run

```bash
python resource_adequacy.py
python resource_adequacy.py --output-json /tmp/resource-adequacy.json
python run_example.py            # writes outputs/default_case.json
python -m unittest discover -s . -p "test_*.py" -v
```

The functions are importable for the Problem Set 6 extensions: `capacity_outage_table`, `AvailableCapacity`, `reliability_metrics`, `perfect_capacity_for_target`, `elcc_mw`, `added_units_elcc_mw`, `solar_elcc_tranches`, `optimal_perfect_capacity`, `implied_voll`, `scarcity_hours_for_cost_recovery`, `DemandCurve` and `clear_capacity_auction`. A full run takes about a second.

## Model

**Outages.** Each thermal unit is a two-state (up/down) unit with a forced outage rate. Outages are independent across units and hours. `capacity_outage_table` builds the exact distribution of MW on outage by convolution in 1 MW steps; the tests check it against brute-force enumeration.

**Metrics.** For net load L in hour h, LOLP(h) = P(available < L) and expected unserved energy is E[max(L − available, 0)].

| Metric | Definition here | Units |
|---|---|---|
| LOLH | Sum of hourly LOLP over the year | hours/year |
| LOLE | Sum over days of LOLP at the day's peak net load | days/year |
| EUE | Sum of hourly expected unserved energy | MWh/year |

The one-day-in-ten-years convention is LOLE = 0.1 days/year. Planning authorities differ in how they count a loss-of-load day or event; this definition is one common choice and is not any specific RTO's rule.

**ELCC.** The load-carrying effective load carrying capability of a resource is the constant load that can be added to the system with the resource while keeping a reliability metric at its value without the resource (Garver 1966). EUE is the default metric because it is smooth in added load; day-based LOLE moves in small jumps because available capacity is integer MW, and the solution notes show what that does to marginal ELCC.

**Economics.** Adding K MW of perfect capacity costs CONE × K and reduces expected outage cost VOLL × EUE(K). Since dEUE/dK = −LOLH(K), the optimum is where expected shortage hours equal CONE / VOLL. The lab also reports the VOLL at which the 0.1 days/year standard would be the optimum, the scarcity hours a peaker needs to recover its fixed cost in an energy-only market, and a capacity auction cleared against a stylized curve.

**Capacity demand curve.** Points (quantity / requirement, price / net CONE): (0.95, 1.5), (1.00, 1.0), (1.05, 0). Price is flat at 1.5 × net CONE below 95% of the requirement and zero above 105%. These parameters are chosen for teaching. They are **not** PJM's Variable Resource Requirement curve parameters, which Problem 6 asks the learner to retrieve from the governing tariff and manual.

## Default case

| Quantity | Value |
|---|---:|
| Installed capacity / UCAP | 1,250 MW / 1,175.8 MW |
| Peak load / installed reserve margin | 1,000 MW / 25.0% |
| Base LOLE / LOLH / EUE | 0.478 d/yr / 1.32 h/yr / 62.1 MWh/yr |
| Perfect capacity to reach 0.1 d/yr | +78.0 MW (LOLH 0.25 h/yr, EUE 10.8 MWh/yr) |
| Optimum at CONE $120,000/MW-yr, VOLL $10,000/MWh | −118.3 MW (LOLH 12.0 h/yr, LOLE 3.78 d/yr) |
| VOLL that makes 0.1 d/yr optimal | about $478,000/MWh |
| ELCC of one new 150 MW unit / five new 30 MW units (both 141 MW UCAP) | 113.7 MW / 138.1 MW |
| Marginal solar ELCC, tranches 1–5 of 100 MW | 29.4, 22.7, 17.1, 12.8, 9.5 MW (cumulative 91.5 MW at 500 MW) |
| Net CONE | $80,000/MW-yr = $219.18/MW-day |
| Long-run auction (entry available) | $219.18/MW-day, 1,253.8 MW cleared |
| Short-run auction, no entry, without / with 30 MW demand response | $328.77 / $303.11 per MW-day |

## Limitations

This is a teaching model, not a resource adequacy study. It omits weather-driven load and outage correlation (including cold-weather common-mode failures), multiple weather years, load forecast uncertainty, planned maintenance, partial outages and derates, storage and energy-limited resources, demand response performance, transmission limits and imports, emergency operating procedures, and the RTO's actual accreditation methods. Solar output is deterministic, so solar ELCC here reflects only the timing of output against load, not its variability. Its outputs must not be represented as PJM, utility or any real system's reliability or capacity values.

## Reference

Garver, L. L. "Effective Load Carrying Capability of Generating Units." *IEEE Transactions on Power Apparatus and Systems* PAS-85, no. 8 (1966): 910–919.
