# Solution Notes: AC Feasibility, Losses, and Model Risk

All results use the synthetic three-bus case. Every number below is reproduced by the [companion lab](../../../projects/power-systems/ac-feasibility-of-dc-opf/README.md) (`python ac_check.py`) and checked by its tests. The memo in Problem 6 has no answer key; a grading checklist follows Problem 5.

## Problem 1: What the DC approximation drops

**AC flow.** With Vᵢ∠θᵢ, series admittance g + jb (g = r/(r² + x²), b = −x/(r² + x²)) and no shunt terms,

> Pᵢⱼ = Vᵢ²g − VᵢVⱼ[g cos(θᵢ − θⱼ) − b sin(θᵢ − θⱼ)]  
> Qᵢⱼ = −Vᵢ²b − VᵢVⱼ[g sin(θᵢ − θⱼ) + b cos(θᵢ − θⱼ)]

The DC expression Pᵢⱼ = (θᵢ − θⱼ)/x follows from three assumptions: **r ≪ x** (so g ≈ 0 and b ≈ −1/x), **flat voltages** (Vᵢ = Vⱼ = 1 pu) and **small angle differences** (sin δ ≈ δ). Reactive flow is then ignored.

**What each removes.** Neglecting r removes **losses**, so the slack must supply more than the DC model says and flows near the slack are larger. Flat voltages remove **voltage variation and reactive flow**: a branch rated in MVA carries both P and Q, so a DC flow at the limit leaves no room for the Q a real branch carries. Linearizing the sine removes **angle nonlinearity**, which matters only for heavily loaded branches with large angle differences.

**Lossless, unity power factor.** Flows are 60.08, 53.26 and 46.74 MW, against DC 60.00, 53.33 and 46.67 MW: differences under 0.2%. With no resistance and no reactive load, the only remaining errors are sin δ against δ and the small voltage drop at bus 3 (0.997 pu). At angle differences of a few degrees, the linearization is not where the DC model fails.

## Problem 2: The DC dispatch in AC

**Solution at the DC dispatch.**

| Bus | Voltage | Angle | Generation |
|---|---:|---:|---|
| 1 | 1.000 | 0° | 114.62 MW, 9.3 MVAr |
| 2 | 1.000 | −3.53° | 86.67 MW, 69.3 MVAr |
| 3 | 0.968 | −6.18° | 0 |

| Branch | MW (sending) | MVAr (sending) | MVA (max end) | Loading |
|---|---:|---:|---:|---:|
| 1–2 | 61.20 | −4.22 | 61.35 | **102.2%** |
| 1–3 | 53.42 | 13.55 | 55.12 | 91.9% |
| 2–3 | 47.49 | 28.46 | 55.36 | 92.3% |

Total losses **1.29 MW**.

**Branch 1–2.** It is 1.35 MVA over its rating. Real power alone is 61.20 MW, already 1.20 MW over: the slack now supplies 1.29 MW of losses, most of which flows out over 1–2. The reactive part adds the rest: √(61.20² + 4.22²) = 61.35 MVA. Reactive flow is small on 1–2 but large on 2–3 (28.5 MVAr), where G2 supplies bus 3's reactive load; 2–3 is within its rating only because its real flow is low.

**Losses and cost.** Losses are I²r on each branch: 0.38, 0.61 and 0.31 MW. The DC dispatch fixed G2 and G3, so the slack absorbs every MW the model left out. Cost rises to **$6,625.81/hour**, $25.81 above the DC figure (1.29 MW at G1's $20).

**G2's reactive output.** 69.3 MVAr at 86.67 MW is an apparent power of **111.0 MVA**. At a 100 MVA rating G2 can supply at most √(100² − 86.67²) = 49.9 MVAr at that output, so the dispatch is not feasible. When G2 hits its limit, bus 2 can no longer hold 1.0 pu: it becomes a PQ bus with Q fixed at 49.9 MVAr, its voltage falls, and bus 3's voltage falls further. Lower voltages raise currents and losses for the same power and can push branches over their MVA ratings even where the DC check passed. The fix is to raise voltage at bus 1, reduce G2's real output to free reactive capability, or add reactive support at bus 3: none of these choices exists in a DC model.

## Problem 3: Losses and prices

**Marginal loss factors.** One more MW of load needs **1.0125 MW** from the slack at bus 2 and **1.0249 MW** at bus 3. Bus 3 is electrically farther from the slack, so the extra MW travels through more resistance and adds more I²r loss. Both marginal rates (1.2% and 2.5%) are well above the average loss rate of 0.65% (1.29 MW on 200 MW of load), because losses grow with the square of the flow.

**Loss-adjusted marginal cost.** At G1's $20/MWh: **$20.25** at bus 2 and **$20.50** at bus 3. The DC LMPs ($50 and $40) price the binding 1–2 constraint: they say what it costs to serve one more MW given that the line is full. The loss-adjusted figures price only losses from the slack and ignore congestion. A full AC LMP would add a congestion component for the 1–2 MVA limit, and the result would differ from both.

**Reference bus.** Loss factors are defined relative to the bus that supplies the next MW. Moving the reference changes every bus's loss factor, and the energy component changes to compensate, so each bus's LMP and every price difference between buses stay the same. Reported loss components are therefore only comparable within one reference convention.

**Over-collection.** Losses are roughly proportional to the square of flow, L ≈ kF². Marginal losses are dL/dF = 2kF, twice average losses L/F = kF. Charging every MW the marginal loss price collects about twice the cost of losses; the surplus has to be returned to market participants by some rule.

## Problem 4: Restoring feasibility

**Redispatch.** Raising G2 to **88.43 MW** (G1 112.84 MW) brings branch 1–2 to 60.00 MVA; 1–3 is at 54.69 MVA and 2–3 at 55.71 MVA. Losses fall slightly to 1.27 MW. Cost is **$6,678.16/hour**.

**Cost split.** Total difference from the DC-OPF: $78.16/hour (1.2%). Losses account for **$25.81** (the AC cost at the DC dispatch); moving 1.76 MW from G1 to G2 to respect the MVA rating adds **$52.35**.

**Equivalent DC limit.** At G2 = 88.43 MW, the DC flow on 1–2 is **58.68 MW**, 97.8% of the rating. At unity power factor the same exercise gives **59.08 MW** (98.5%).

**Fragile derates.** The equivalent limit depends on the operating point: load power factor, voltage schedule and the losses carried by the line all move it. A fixed derate is either conservative (wasting transfer capability) or not conservative enough when conditions change. An iterative scheme must, each pass, re-solve the AC power flow at the market solution, update loss factors and the linearized flow sensitivities, and reset the effective limits before re-solving the DC model.

## Problem 5: Sensitivity

| Load power factor | Losses (MW) | Bus 3 voltage (pu) | G2 MVAr | Max loading |
|---:|---:|---:|---:|---:|
| 1.00 | 1.17 | 0.991 | 13.7 | 101.6% |
| 0.95 | 1.29 | 0.968 | 69.3 | 102.2% |
| 0.90 | 1.40 | 0.957 | 96.0 | 103.3% |

**Most sensitive.** G2's reactive output: it rises from 14 MVAr at unity power factor to 69 and then 96 MVAr as power factor falls from 0.95 to 0.90, because G2 alone supplies bus 3's reactive load across branch 2–3 while also holding its own voltage. At 0.90 G2 would need 129 MVA, far beyond a 100 MVA rating. Voltage and reactive capability bind before thermal limits do.

**When DC is worse or better.** Worse: heavily loaded long lines (large angles and losses), weak systems with little voltage support, and distribution-like networks with high r/x where losses and voltage drop dominate. Better: lightly loaded, well-compensated high-voltage networks with low r/x and tightly controlled voltages, which is where market models use it.

## Memo grading checklist

- The decision and the DC quantity used are stated in the first paragraph.
- Each omission comes with a number from this case: losses 1.29 MW and $25.81/hour; 1–2 at 102.2% of its MVA rating; bus 3 at 0.968 pu; G2 at 111 MVA against a 100 MVA rating; AC-feasible cost $78.16/hour above DC; equivalent DC limit 97.8% of rating.
- Conditions for larger errors are named (loading, r/x, voltage support, reactive limits, contingencies).
- Checks are specific and ranked, and the memo says which decisions should not rest on the DC result.
- The memo does not generalize the three-bus magnitudes to a real network.
