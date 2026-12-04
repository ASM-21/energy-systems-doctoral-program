# Solution Notes: Market Power, Pivotal Suppliers, and Mitigation

All results use the synthetic single-node case. Every number below is reproduced by the [companion lab](../../../projects/energy-economics/market-power-screens/README.md) and checked by its tests. Profit is short-run operating profit only.

## Problem 1: Competitive benchmark

| Unit | Cost | Peak (4,000 MW) | Shoulder (3,000 MW) |
|---|---:|---:|---:|
| A1 | 20 | 1,000 | 1,000 |
| B1 | 25 | 800 | 800 |
| C1 | 30 | 900 | 900 |
| A2 | 35 | 500 | 300 (marginal) |
| D1 | 40 | 600 | 0 |
| B2 | 45 | 200 (marginal) | 0 |
| E1 | 60 | 0 | 0 |
| A3 | 90 | 0 | 0 |
| **Price** | | **$45** | **$35** |

Owner A's profit: at peak 1,000 × (45 − 20) + 500 × (45 − 35) = **$30,000**; at shoulder 1,000 × (35 − 20) + 300 × 0 = **$15,000**. Every unit priced below the clearing price runs at capacity, the marginal unit runs partly, and every unit above is off.

## Problem 2: Structural screens

**Shares and HHI.** Capacity: A 1,800 (36%), B 1,200 (24%), C 900 (18%), D 600 (12%), E 500 (10%). Capacity HHI = 36² + 24² + 18² + 12² + 10² = **2,440**. Dispatched output at peak: A 1,500 (37.5%), B 1,000 (25%), C 900 (22.5%), D 600 (15%), E 0. Dispatch HHI = **2,762.5**. Dispatch shares describe who is producing in this hour, and E's capacity is idle, so dispatch concentration is higher. Neither measures price-setting ability directly; the ability to move price depends on the shape of the residual supply curve each owner faces, which concentration indices do not capture.

**RSI.** Total capacity is 5,000 MW.

| Owner | RSI at peak | RSI at shoulder |
|---|---:|---:|
| A | 3,200 / 4,000 = **0.800** | 3,200 / 3,000 = 1.067 |
| B | 3,800 / 4,000 = **0.950** | 1.267 |
| C | 4,100 / 4,000 = 1.025 | 1.367 |
| D | 4,400 / 4,000 = 1.100 | 1.467 |
| E | 4,500 / 4,000 = 1.125 | 1.500 |

**Pivotal owners:** A and B at peak; none at shoulder.

**Joint pivotality at shoulder.** The two largest owners hold 3,000 MW; the rest hold 2,000 MW < 3,000 MW demand, so A and B are **jointly pivotal**. If they behave as one (explicit coordination, or tacit coordination in a repeated game with observable offers), they can set any price up to the cap. A grouped test is a conservative screen against that possibility. It assumes the grouped suppliers could act together; it does not show that they do.

**Concentration versus pivotality.** Low HHI with pivotal suppliers: ten owners with 100 MW each (HHI 1,000) and demand 950 MW; every owner's RSI is 900 / 950 < 1. High HHI with none pivotal: two owners with 5,000 MW each (HHI 5,000) and demand 4,000 MW; each RSI is 1.25. Concentration describes the distribution of capacity; pivotality describes capacity relative to demand in a given hour.

## Problem 3: Withholding incentives

**Peak (4,000 MW).**

| Strategy | Price | A output (MW) | A profit |
|---|---:|---:|---:|
| (a) All at cost | $45 | 1,500 | $30,000 |
| (b) Withhold A2 | $60 (E1 marginal, 300 MW) | 1,000 | $40,000 |
| (c) A2 offered at $59 | $59 (A2 marginal, 300 MW) | 1,300 | $46,200 |
| (d) All A units at cap | $1,000 | 800 (from A1) | $784,000 |

(b): the stack without A2 reaches 3,700 MW after B2, so E1 supplies 300 MW at $60. A loses A2's $5,000 but gains $15 on 1,000 MW of A1: 1,000 × 40 = $40,000.

(c): A2 now sits behind B2. After B2 the stack holds 3,700 MW, so A2 supplies the last 300 MW and sets the price: 1,000 × (59 − 20) + 300 × (59 − 35) = **$46,200**. Economic withholding beats physical withholding because A2 still earns a margin on the units it sells.

**Profit along A2's offer.** For offers from $35 up to $45, A2 stays ahead of B2 and runs fully; B2 still sets the price at $45 and A's profit stays **$30,000**. Just above $45, A2 falls behind B2 and runs only 300 MW at a price barely above $45, so profit dips to about 1,000 × 25 + 300 × 10 = **$28,000**. From there profit is 1,000 × (o − 20) + 300 × (o − 35) = 1,300 o − 30,500, rising $1,300 per $1/MWh of offer, toward $47,500 as the offer approaches $60. Above $60, E1 undercuts A2: E1 supplies the 300 MW at $60, A2 is off, and profit returns to **$40,000**, the physical-withholding result. The best economic-withholding offer sits just below the next competitor's offer.

(d): without A, the market can supply only 3,200 MW, so 800 MW must come from A at whatever A asks. Clearing takes A's units in cost order at the tied $1,000 offer, so A1 supplies the 800 MW: 800 × (1,000 − 20) = **$784,000**, about 26 times the competitive profit.

**Shoulder (3,000 MW).**

| Strategy | Price | A output (MW) | A profit |
|---|---:|---:|---:|
| (a) All at cost | $35 | 1,300 | $15,000 |
| (b) Withhold A2 | $40 (D1 marginal, 300 MW) | 1,000 | $20,000 |
| (d) All A units at cap | $60 (E1 marginal, 300 MW) | 0 | $0 |

A is not pivotal at shoulder, yet withholding A2 still raises its profit by a third, because the stack is upward sloping and A has 1,000 MW of inframarginal output. Strategy (d) fails completely: the other owners can serve the whole load, and A is displaced.

**What a pivotal test measures.** It measures the **ability to set an arbitrary price**, bounded only by the offer cap, regardless of competitors' offers. It does not measure the incentive to withhold, which exists for any owner with inframarginal output on a rising supply curve. A non-pivotal owner can still profitably raise price within the range set by competitors' offers; a pivotal owner can raise it without limit.

## Problem 4: Mitigation design

1. **Peak:** A is pivotal, so its cap-level offers are replaced by cost. Price returns to **$45**, A's profit to **$30,000**. **Shoulder:** no owner is pivotal, the rule does not trigger, and A's cap-level offers stand. Price is **$60** and A earns **$0**; the market disciplined A without mitigation.
2. **For leaving (c) alone at shoulder:** the price effect is bounded by competitors' offers, a $5/MWh increase here; prices somewhat above marginal cost are how peaking and mid-merit units recover fixed costs, and mitigating every markup recreates missing money. **Against:** repeated small markups across many hours can transfer more than rare spikes, and a structural trigger is blind to them. Which side wins depends on whether the market has an explicit scarcity or capacity mechanism that is meant to cover fixed costs.
3. A **structural** trigger catches a pivotal supplier even before it acts, but mitigates every pivotal hour, including ones with competitive offers, and misses non-pivotal withholding like (b) at shoulder. A **conduct-and-impact** trigger catches non-pivotal withholding that moves price by more than the threshold, but misses withholding that stays under either threshold and can be gamed by bidding just inside it.
4. Reference-level methods: **cost-based** (fuel, variable O&M, emissions), exposed to cost-verification error and to omitted opportunity costs for energy-limited or emissions-limited units; **offer-based** (a historical average of accepted offers in competitive hours), exposed to drift if past offers already included markups; **price-based** (historical LMPs at the unit's location), exposed to circularity when the unit itself set those prices.
5. E1 is the peaker. It earns only in hours when the price exceeds $60. Mitigating every pivotal hour to cost caps E1's margin in exactly the scarce hours it needs, so mitigation must be paired with scarcity pricing or a capacity mechanism; otherwise it strengthens the missing-money problem.

## Problem 5: Cournot competition and the Lerner index

**Best responses.** Firm *i* maximizes (100 − 0.01(q₁ + q₂) − c*ᵢ*) q*ᵢ*. First-order conditions:

- q₁ = (90 − 0.01 q₂) / 0.02 = 4,500 − 0.5 q₂
- q₂ = (75 − 0.01 q₁) / 0.02 = 3,750 − 0.5 q₁

Solving: q₁ = **3,500 MW**, q₂ = **2,000 MW**, Q = 5,500 MW, P = 100 − 55 = **$45/MWh**.

**Lerner and elasticity.** L₁ = (45 − 10) / 45 = **0.778**; L₂ = (45 − 25) / 45 = **0.444**. Elasticity ε = (1 / 0.01) × 45 / 5,500 = **0.818**. Shares s₁ = 7/11, s₂ = 4/11. Check: s₁ / ε = 0.636 / 0.818 = 0.778 and s₂ / ε = 0.364 / 0.818 = 0.444. The identity follows from each firm's FOC: P − c*ᵢ* = b q*ᵢ* = P s*ᵢ* / ε.

**Weighted Lerner.** Σ s*ᵢ* L*ᵢ* = Σ s*ᵢ*² / ε = HHI / ε = (65/121) / 0.818 = **0.657** (HHI = 5,372 on the 10,000 scale). The identity justifies HHI as a markup screen **only** inside a symmetric-information Cournot model with constant marginal costs, no capacity limits and a known elasticity. It does not justify HHI in hours when capacity limits bind, when demand is nearly inelastic, or when contracts change exposure, which is most of the time in electricity.

**Welfare.**

| Measure | Value |
|---|---:|
| Consumer surplus ½ × (100 − 45) × 5,500 | $151,250 |
| Producer surplus 35 × 3,500 + 20 × 2,000 | $162,500 |
| Cournot total surplus | $313,750 |
| Efficient total surplus (P = 10, Q = 9,000) | $405,000 |
| **Deadweight loss** | **$91,250** |
| Production inefficiency: 2,000 × (25 − 10) | $30,000 |
| Allocative loss: ½ × (45 − 10) × (9,000 − 5,500) | $61,250 |

**Forward contract.** With 1,500 MW sold forward, firm 1's spot FOC is 100 − 0.01 Q − 0.01 (q₁ − 1,500) − 10 = 0, so 0.02 q₁ + 0.01 q₂ = 105. With firm 2's unchanged condition 0.01 q₁ + 0.02 q₂ = 75: q₁ = **4,500**, q₂ = **1,500**, P = **$40**. Withholding raises the price only on the uncontracted 3,000 MW, so firm 1's gain from withholding shrinks and it expands output. Allaz and Vila (1993) show that strategic forward sales can push Cournot outcomes toward competition; Bushnell, Mansur and Saravia (2008) find that vertical arrangements and retail obligations, which act like forward positions, explain much of the difference in market performance across restructured U.S. markets.

**Inelastic demand.** As ε → 0, L*ᵢ* = s*ᵢ* / ε grows without bound, so a pure Cournot model with inelastic load predicts arbitrarily high prices. In practice the elasticity that matters is that of each firm's **residual** demand, which includes fringe supply, imports and any price-responsive load, and the offer cap bounds the price. The Cournot case here is best read as a longer-horizon or residual-demand approximation, not as real-time load.

## Problem 6: Market monitoring in practice

There is no answer key: the exercise is to read the primary documents. A complete answer records exact titles, versions, effective dates and page or section references, reports figures exactly as published, and lists every definitional difference between the actual test and the generic screen (how supply is counted, which suppliers are grouped, which demand or constraint is tested, and what happens when a supplier fails). Do not paraphrase a secondary summary as the rule.

## Problem 7: Computational extension

The lab reproduces Problems 1–5. For the demand sweep, A becomes pivotal when demand exceeds 3,200 MW, the capacity of the other owners, and strategy (d) jumps from zero profit to cap-level profit at that point. Adding a sixth owner with 400 MW raises total capacity to 5,400 MW, lifts A's peak RSI to 3,600 / 4,000 = 0.9, and cuts the output A sells at the cap under (d) to 400 MW, halving that profit. Report your own sweep and explanation; the numbers above are a check, not the answer to part 4.
