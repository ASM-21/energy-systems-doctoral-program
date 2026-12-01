# DER Interconnection Screens Beyond Steady-State Voltage and Thermal Limits

## Research question

A distribution DER can pass the steady-state overvoltage and thermal checks of the [radial screen](../radial-der-hosting-capacity/README.md) and the [AC power-flow lab](../ac-power-flow-newton/README.md) and still be limited by something else. On the same synthetic feeder, which of four standard distribution screens binds first, and how far apart are they?

1. **Short-circuit contribution.** How much does an inverter-based DER (current-limited near 1.1 to 1.2 times rated current) change available fault current compared with a synchronous machine of the same rating, and does either pass a stated fault-contribution threshold?
2. **Rapid voltage change (RVC).** How large is the voltage step at the point of common coupling (PCC) when the DER's full output is lost suddenly, compared with a stated 3% limit and a 5% alternate?
3. **Penetration and reverse power.** Where does the classic 15%-of-peak-load screen sit relative to the 100%-of-minimum-load screen and to the DER level at which real power actually reverses at the substation?
4. **Volt-var.** How much hosting capacity does the IEEE 1547-2018 Category B default volt-var curve recover relative to unity power factor when it is solved inside the AC power flow?

This is an educational, balanced positive-sequence model on a synthetic feeder. It reproduces the logic of common screens; it is not an interconnection study and does not encode any utility's criteria.

## Network, bases and signs

**Feeder.** The four-bus radial feeder of [radial-der-hosting-capacity](../radial-der-hosting-capacity/README.md) (`data/buses.csv`, `data/lines.csv`), read directly from that project, with the DER at bus 4 (end of the 2-4 lateral). Peak load is 400 kW. The line impedances are fixed in ohms, so the same feeder is studied on a 12.47 kV base (electrically stiff) and a 4.16 kV base (the same ohms matter about nine times more), exactly as in the AC lab.

**AC solver.** `ac-power-flow-newton/acpf.py` is imported with `importlib` and registered in `sys.modules` (as that lab's `run.py` imports the radial screen), so there is one Newton-Raphson implementation and one feeder conversion in the repository.

**Per unit.** \(S_b = 1\) MVA three-phase, \(V_b\) = line-to-line kV of the case,

\[
Z_b = \frac{V_b^2}{S_b},\qquad I_b = \frac{S_b}{\sqrt{3}\,V_b}\ \text{(kA when } S_b \text{ is in MVA and } V_b \text{ in kV)}.
\]

At 12.47 kV, \(Z_b = 155.5\ \Omega\) and \(I_b = 46.3\) A; at 4.16 kV, \(Z_b = 17.31\ \Omega\) and \(I_b = 138.8\) A. A DER rated \(S\) kVA has rated current \(S/(\sqrt3 V_b)\) A, i.e. \(S/1000\) pu on this base.

**Signs.** Bus injections are generation minus load. DER reactive power \(Q > 0\) injects (raises voltage), \(Q < 0\) absorbs. Substation real power is the from-end flow on branch 1-2: positive is forward flow into the feeder, negative is reverse flow. A percent change in fault current is \(100\,(I_\text{with DER} - I_\text{without})/I_\text{without}\); a negative change through a device is desensitization (that device sees less current for the same fault).

**Source.** The substation bus has an available three-phase fault current of 10 kA at X/R = 10 on both bases (synthetic). Behind it is an ideal EMF \(E = 1.0\) pu and a Thevenin impedance

\[
|Z_s| = \frac{E}{I_\text{sc}/I_b},\qquad R_s = \frac{|Z_s|}{\sqrt{1 + (X/R)^2}},\qquad X_s = (X/R)\,R_s .
\]

Steady-state checks (screens 3 and 4) hold bus 1 at 1.0 pu, as a substation regulator would. The RVC screen adds bus 0 (the EMF) behind \(Z_s\) so the substation bus can move during an event faster than the regulator.

## Screen 1: short-circuit contribution

Bolted three-phase fault at each feeder bus, prefault voltage \(E\) everywhere, load current neglected. The bus impedance matrix \(Z = Y^{-1}\) holds the lines, \(1/Z_s\) at bus 1 and, for a synchronous DER, its subtransient admittance at the DER bus with \(X''_d\) converted from machine to system base, \(X''_{d,\text{sys}} = X''_{d,\text{mach}}\,S_b/S_\text{DER}\). By superposition with a fault at bus \(k\),

\[
I_f = \frac{V^0_k + (Z I_\text{inj})_k}{Z_{kk}},\qquad V = V^0 + Z I_\text{inj} - Z_{:,k} I_f .
\]

An inverter is a current source of magnitude \(m\,I_\text{rated}\) (\(m = 1.2\), with 1.1 as a sensitivity) at the angle that makes its contribution add in phase with the grid's at the fault, which is the conservative case. A synchronous machine has \(I_\text{inj} = 0\) and is represented in \(Z\). The screen compares the DER's own current at a fault on its PCC with the no-DER fault current there against a 10% threshold. Because both contributions are linear in rating, the passing limit is closed form:

\[
S_\text{max,inv} = \frac{0.10\,I_\text{sc,PCC}\,\sqrt3 V_b}{m},\qquad S_\text{max,sync} = \frac{0.10\,I_\text{sc,PCC}\,\sqrt3 V_b\,X''_d}{E}.
\]

Hand check at 12.47 kV: \(I_\text{sc,PCC} = 2.686\) kA, so \(S_\text{max,inv} = 0.2686 \times 21.60 / 1.2 = 4.83\) MVA and \(S_\text{max,sync} = 0.2686 \times 21.60 \times 0.20 = 1.16\) MVA. The 4.2 to 1 ratio is just \((E/X''_d)/m = 5/1.2\).

Three synthetic protective devices are checked: the substation breaker on 1-2 and fuses on the 2-3 and 2-4 laterals. For each the code reports the change in current for faults it must clear (downstream), the largest current it ever carries (against its interrupting rating), and the largest current it carries for faults that are *not* downstream of it. On a radial feeder without DER that last value is zero, so anything there is DER back-feed toward the source, the classic sympathetic-trip concern.

## Screen 2: rapid voltage change

Two AC solutions with the source EMF and impedance included: before, with the DER at full output (and volt-var solved, if selected); after, the same loads with the DER's P and Q at zero, before any regulator, capacitor or LTC acts. The step at the PCC is

\[
\text{RVC} = 100\,\frac{|V_\text{before} - V_\text{after}|}{V_\text{nom}}\ \% .
\]

The limit is a stated lab parameter, 3% with 5% as an alternate. The concept of limiting DER-caused rapid voltage change comes from IEEE 1547-2018; the lab applies it to a sudden loss of full output, a common screening use. No standard text is reproduced, and the numbers are teaching parameters, not a citation of any one requirement.

Hand check: for small output the step is close to \(\Delta V \approx (R_\text{th} P + X_\text{th} Q)/V^2\) with the Thevenin path from the EMF to bus 4. At 4.16 kV, \(R_\text{th} = 0.0014 + 1.90/17.31 = 0.111\) pu, so 300 kW at unity gives about 3.3%; the AC model gives 3.25%. The path is resistive (\(R_\text{th}/X_\text{th} = 1.44\)), so real power, not reactive power, sets the step.

## Screen 3: penetration screens and reverse power

* 15% screen: \(P_\text{DER} \le 0.15\,P_\text{peak}\).
* Minimum-load screen: \(P_\text{DER} \le 1.00\,P_\text{min}\).

Both are size proxies for "might this DER push power back toward the substation?". The concept sources are the FERC Small Generator Interconnection Procedures (the 15% of line-section peak load screen and a 10% fault-contribution screen) and the supplemental review added by FERC Order No. 792 (100% of minimum load). The usual explanation of the 15% screen is that daytime minimum load was assumed to be roughly 30% of peak, so 15% of peak is roughly half of minimum load; that assumption is not checked here. The lab finds the AC reverse-flow onset (substation P = 0) by bisection, with loads scaled uniformly to a minimum-load fraction of peak, and compares both rules with it and with the steady-state and RVC limits.

## Screen 4: volt-var inside the AC power flow

The IEEE 1547-2018 Category B default curve, with reactive power as a fraction of DER nameplate kVA:

| V (pu) | 0.92 | 0.98 | 1.02 | 1.08 |
|---|---:|---:|---:|---:|
| Q / S_rated | +0.44 | 0 | 0 | -0.44 |

linear between points and flat outside them. The inverter is sized \(S_\text{rated} = 1.1\,P\) and real power is never curtailed, so \(|Q| \le \sqrt{S_\text{rated}^2 - P^2} = 0.458\,P\), slightly below the curve's end point \(0.44 \times 1.1 = 0.484\,P\).

The curve depends on the PCC voltage and the voltage depends on Q, so the steady state is a fixed point \(q = g(q) = Q_\text{curve}(V(q))\), where each evaluation of \(V(q)\) is a full Newton solve. The outer iteration is damped:

\[
q \leftarrow q + a\,\big(g(q) - q\big),\qquad 0 < a \le 1 .
\]

On the sloped part of the curve \(g'(q^*) = -k\) with loop gain \(k = (\text{curve slope}) \times dV/dQ \ge 0\), so the local error shrinks by \(|1 - a(1+k)|\) per iteration and the iteration converges whenever \(k < 2/a - 1\). Plain substitution (\(a = 1\)) needs \(k < 1\); the tests show a synthetic loop with \(k = 3\) that oscillates between the curve limits undamped and converges at \(a = 0.25\). The lab uses \(a = 0.5\), stops at a residual of \(10^{-6} S_\text{rated}\), and raises an error if the outer loop fails.

Hand check: \(dV/dQ\) at bus 4 is close to the per-unit path reactance from the regulated bus, \(X = (0.45 + 0.65)/17.31 = 0.0636\) pu at 4.16 kV. For 700 kW the curve slope is \(0.44 \times 0.77 / 0.06 = 5.65\) pu Q per pu V, so \(k \approx 0.359\); the finite-difference value on the AC model is 0.3588, the predicted rate \(|1 - 0.5 \times 1.359| = 0.3206\), and the observed ratio of successive residuals is 0.3206.

Hosting capacity is the largest DER level on a 10 kW grid before the first violation of each criterion: 0.95 to 1.05 pu at every bus, branch apparent-power ratings, and the RVC limits. Minimum load is 25% of peak (synthetic).

## Data

`data/screen_inputs.json` holds every parameter of the screens: source fault current and X/R, DER bus and technology parameters (inverter multiple 1.2 and 1.1, \(X''_d = 0.20\) pu on machine base, 1.1 kVA per kW), protective devices and interrupting ratings, minimum-load fraction, thresholds, and the volt-var curve points. All values are **synthetic teaching inputs**, chosen to be in a plausible range; none comes from a utility, study, tariff or internal criterion. The feeder data are read from the radial lab unchanged.

## Run

```bash
python -m pip install -r requirements.txt
python run.py                          # 12.47 kV and 4.16 kV, 500 kVA for screen 1, 10 kW grid
python run.py --step-kw 50 --output-dir /tmp/screens
python -m unittest discover -s . -p "test_*.py" -v
```

`run.py` prints four tables and writes `screen1_fault_contribution.csv`, `screen2_rapid_voltage_change.csv`, `screen3_penetration_reverse_flow.csv` and `screen4_volt_var_hosting.csv` to `outputs/` (about 10 seconds on a laptop).

## Results this code produces

**Screen 1, 500 kVA DER at bus 4.** No-DER fault current at bus 4 is 2.69 kA at 12.47 kV and 1.02 kA at 4.16 kV.

| Case | DER share of PCC fault current | 10% screen | Breaker change, fault at bus 3 | Back-feed through 2-4 fuse | Largest rating passing 10% |
|---|---:|---|---:|---:|---:|
| 12.47 kV, inverter | 1.0% | pass | -0.3% | 28 A | 4,834 kVA (5,273 at m = 1.1) |
| 12.47 kV, synchronous | 4.3% | pass | -0.6% | 115 A | 1,160 kVA |
| 4.16 kV, inverter | 8.1% | pass | -3.2% | 83 A | 615 kVA (671 at m = 1.1) |
| 4.16 kV, synchronous | 33.9% | fail | -4.5% | 313 A | 148 kVA |

No device exceeds its interrupting rating in any case. The weak 4.16 kV feeder is where both DER technologies begin to desensitize the substation breaker for a fault on the neighbouring lateral.

**Screen 2, minimum load (25% of peak), RVC at the PCC.**

| DER kW | 12.47 kV, unity | 4.16 kV, unity | 4.16 kV, volt-var (kvar) |
|---:|---:|---:|---:|
| 100 | 0.13% | 1.11% | 1.11% (0) |
| 300 | 0.38% | 3.25% | 3.18% (-9) |
| 500 | 0.63% | 5.28% | 4.70% (-77) |
| 700 | 0.88% | 7.23% | 5.90% (-176) |

**Screen 3, rules versus AC reverse-flow onset (unity power factor).** The 15% rule is a fixed 60 kW; the minimum-load rule tracks minimum load; the AC onset is minimum load plus feeder losses (within 0.2 kW at 12.47 kV and 1.3 kW at 4.16 kV for the rows shown).

| Minimum load, % of peak | 15% rule | 100% min-load rule | AC onset, 12.47 kV | AC onset, 4.16 kV | 15% rule avoids reverse flow? |
|---:|---:|---:|---:|---:|---|
| 5 | 60 kW | 20 kW | 20.0 kW | 20.0 kW | no |
| 10 | 60 kW | 40 kW | 40.0 kW | 40.1 kW | no |
| 15 | 60 kW | 60 kW | 60.0 kW | 60.2 kW | yes (at the edge) |
| 25 | 60 kW | 100 kW | 100.1 kW | 100.5 kW | yes |
| 40 | 60 kW | 160 kW | 160.1 kW | 161.3 kW | yes |

The 15% rule is conservative against reverse flow only when minimum load exceeds 15% of peak; on a lightly loaded feeder it admits DER that exports. Both rules are far below the 4.16 kV technical limits at 25% minimum load (270 kW for RVC at 3%, 540 kW steady state), so on this feeder reverse flow itself, not voltage or thermal loading, is what the two rules are actually protecting.

**Screen 4, hosting capacity on a 10 kW grid.**

| Case | Unity pf | Volt-var | Gain | Binds with volt-var | Q at HC | Loop gain k | Outer iterations |
|---|---:|---:|---:|---|---:|---:|---:|
| 12.47 kV, peak load | 890 kW | 890 kW | 0 | thermal (2-4) | 0 (deadband) | 0 | 1 |
| 12.47 kV, minimum load | 820 kW | 820 kW | 0 | thermal (2-4) | 0 (deadband) | 0 | 1 |
| 4.16 kV, peak load | 750 kW | 860 kW | +110 | thermal (was voltage) | -193 kvar | 0.45 | 11 |
| 4.16 kV, minimum load | 540 kW | 650 kW | +110 | voltage | -157 kvar | 0.33 | 13 |

The unity-power-factor values reproduce the AC lab (first violations at 900 kW and 760 kW at peak load are the next grid points). At 12.47 kV the PCC never leaves the 0.98 to 1.02 deadband before the thermal limit, so volt-var does nothing. At 4.16 kV volt-var recovers 110 kW of voltage-limited capacity, but the absorbed vars lower the thermal limit (860 versus 890 kW at peak, 780 versus 820 kW at minimum load), so at peak load the binding constraint moves from voltage to thermal. On the same weak feeder the 3% RVC limit binds at 260 to 270 kW with or without volt-var, because the curve is still in its deadband at that output; volt-var raises the 5% RVC limit at minimum load from 470 to 540 kW.

## Required interpretation

1. Derive \(S_\text{max}\) for both DER types from the fault-screen definition and explain why the inverter limit is about four times the synchronous one regardless of feeder.
2. Explain the sign of the breaker's change for a bus-3 fault and why the bus-2 fault shows zero change for an inverter. What protection risk does each represent?
3. Reproduce the 4.16 kV, 300 kW RVC by hand from \(R_\text{th}\) and explain why volt-var helps RVC so little at that output.
4. State, for each minimum-load fraction, whether the 15% rule and the 100% minimum-load rule are conservative relative to reverse flow and to the technical limits on each base.
5. Compute the volt-var loop gain by hand, predict the iteration count for \(a = 0.5\), and find the damping that would converge fastest (\(a = 1/(1+k)\)).
6. Explain why volt-var can raise voltage-limited hosting capacity but lower thermal-limited hosting capacity, and why it changes nothing on the 12.47 kV feeder.
7. Rank the screens by binding level on each base and say which ones a steady-state hosting-capacity map would miss.

## Assumptions and limits

* Balanced positive sequence only. The fault screen covers bolted three-phase faults; no single-line-to-ground faults, ground sources, transformer winding connections, fault resistance, prefault load current, DC offset, or subtransient-to-transient decay. Real inverter fault response depends on its controls and can include negative-sequence current; the in-phase current source is a conservative bound, not a model of any product.
* Protection is checked as current magnitudes only, with no time-current coordination, reclosing, or anti-islanding analysis.
* RVC is a two-snapshot comparison with no regulator, capacitor or LTC action and no flicker or time-series analysis. The before state has bus 1 slightly away from 1.0 pu because the EMF, not the bus, is held; the step is insensitive to that.
* One DER at one bus; the screens' "aggregate DER on the circuit" language is represented by that one unit. Loads are constant power and scale uniformly between peak and minimum. Ratings are apparent-power limits, not conductor ampacity.
* Volt-var is a steady-state fixed point with no response time, no autonomously adjusting reference voltage, and watt priority. Hosting capacity assumes each criterion fails monotonically along the 10 kW grid.
* Thresholds and inputs are lab parameters. A real interconnection review uses the utility's validated model, its approved procedures and the current editions of the governing standards; nothing here substitutes for that.
