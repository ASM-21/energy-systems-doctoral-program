# Y1-01 Power-Flow and Distribution Modeling Lab: Validation Record

**Scope:** the computational lab sequence of [Y1-01 Power Systems](../../courses/year-1/y1-01-power-systems/README.md), from a small transmission power-flow case to a radial distribution feeder with DER.  
**Status:** the lab materials meet the acceptance criteria below. This is a record of what the repository's code and tests demonstrate. It is not evidence that a learner has completed the course; the course stays governed by its own completion gate.  
**Last checked:** 2026-12-24, by running each lab's tests and `ac-power-flow-newton/validation.py`. Numbers quoted here come from those runs or from the cited lab README, which states how its numbers were produced.

## The lab sequence

| Step | Lab | Model | Data |
|---|---|---|---|
| 1 | [Three-bus DC power flow](three-bus-dc-power-flow/README.md) | Lossless linear B-prime power flow, 100 MVA base | Synthetic three-bus case |
| 2 | [AC power flow by Newton-Raphson](ac-power-flow-newton/README.md), Part A | Full balanced AC Newton-Raphson with a Gauss-Seidel cross-check and a DC comparison | Synthetic three-bus case (same reactances as step 1, plus resistance, charging, a PV bus) |
| 3 | [Radial DER hosting-capacity screen](radial-der-hosting-capacity/README.md) | First-order radial voltage-drop and branch-MVA screen | Synthetic four-bus feeder |
| 4 | [AC power flow by Newton-Raphson](ac-power-flow-newton/README.md), Part B, and `validation.py` | The step 3 feeder solved with full AC: matched comparison, error envelope, convergence limits | The same feeder files, read directly |
| 5 | [DER interconnection screens](der-interconnection-screens/README.md) | Fault contribution, rapid voltage change, penetration and volt-var screens on the same feeder and solver | Same feeder, synthetic source data |
| 6 | [IEEE 13-node OpenDSS benchmark](radial-der-hosting-capacity/benchmarks/ieee13-opendss/README.md) | Unbalanced three-phase AC simulation in DSS-Python 0.15.4 | Published IEEE 13-node test feeder at a pinned commit, downloaded at run time, not redistributed |
| 7 | [Flexible interconnection](flexible-interconnection/README.md) | 24-hour LP for PV plus storage under fixed, scheduled and dynamic export envelopes | Synthetic 24-hour profile |

## Acceptance criteria and evidence

| Criterion | Evidence in the repository | Verdict |
|---|---|---|
| State equations, sign conventions, bases and assumptions | DC: B-prime equations, slack removal, MW conversion on 100 MVA ([README](three-bus-dc-power-flow/README.md)). AC: admittance matrix, polar Newton system and analytic Jacobian, bus types, injection sign (generation minus load), pi-equivalent branches, 100 MVA and 1 MVA bases ([README](ac-power-flow-newton/README.md) and the `acpf.py` docstring). Radial screen: downstream aggregation and voltage recursion, reverse-flow sign ([README](radial-der-hosting-capacity/README.md)). Per-unit current and impedance bases at 12.47 and 4.16 kV, DER reactive sign, fault-current sign ([DER screens README](der-interconnection-screens/README.md)). Each README lists its assumptions and limits. | Met |
| Reproducible case data with provenance or explicit synthetic labeling | Every in-repo case (three-bus, feeder, DER-screen source, 24-hour profile) is committed CSV labeled synthetic in its README. The IEEE 13-node case is fetched from `dss-extensions/electricdss-tst` at commit `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` with the engine pinned (`dss-python==0.15.4`), and both are written into every output. | Met |
| Power-flow solution with convergence and validation checks | Newton converges in 3 iterations on the three-bus case with mismatch 4.7e-1, 6.6e-3, 2.2e-6, 2.4e-13 pu (quadratic, tested); Gauss-Seidel agrees to 4.5e-11 pu; DC angles differ from AC by at most 0.114 degrees; nonconvergence is reported, never returned as a number (tested). New in `validation.py`: nodal balance rebuilt branch by branch matches the specification to 2.4e-13 pu (three-bus) and 5.8e-14 pu (feeder at 900 kW); the located convergence boundary and the erratic behaviour near it are documented (see below). The IEEE 13-node benchmark records OpenDSS convergence and iteration counts (2 baseline, 4 with 500 kW PV in the pinned CI run). | Met |
| Voltage/thermal constraint analysis and sensitivity cases | Radial screen: first thermal violation at 900 kW, overvoltage at high PV, reverse-flow flags, hosting-capacity sweeps (tested). Matched AC sweep: voltage base (12.47 and 4.16 kV) and DER reactive power (unity and absorbing 0.3 kvar/kW) sensitivities, with the binding criterion named in each case. IEEE 13-node six-point PV sweep. Flexible-interconnection envelope and no-battery sensitivities. | Met |
| Tests and clean-run instructions | Every lab has a `Run` section and unit tests that CI runs for each project (`.github/workflows/test-python.yml`); the IEEE 13-node benchmark has its own workflow (`.github/workflows/ieee13-benchmark.yml`) with 8 utility tests plus the baseline, PV, comparison and sweep runs. Local counts on 2026-12-24: three-bus DC 6, radial screen 8, AC Newton 27 (11 new in `test_validation.py`), DER screens 32. The flexible-interconnection suite (9 tests) needs SciPy and runs in CI. | Met |
| Technical interpretation that separates the educational model from utility-grade studies | Every README has a limitations section, and the power-systems [learning path](README.md) lists interpretation rules. The AC lab states it is balanced positive-sequence only; the OpenDSS page states the benchmark does not validate the synthetic feeder; the flexible-interconnection page states its envelopes are not tariffs. `validation.py` adds the point that a converged solution is not an acceptable operating point. | Met |

## The matched comparison of the screen against AC

The question left open earlier in the course was whether the simplified radial model had been checked against an AC solution on the *same* network, with documented convergence and validation limits. Part B of the AC lab does this: it reads the radial screen's own feeder files and imports the screen's own code, so topology, impedances, loads and DER placement are identical by construction. The error envelope from `python validation.py` (DER at bus 4, 10 kW steps, 0 to 3 MW):

| Case | Largest max-voltage error, whole sweep | Inside the 0.95 to 1.05 pu band | First violation, screen / AC |
|---|---:|---:|---|
| 12.47 kV, unity power factor | 0.0013 pu | 0.0013 pu | 900 / 900 kW (thermal) |
| 4.16 kV, unity power factor | 0.0700 pu | 0.0041 pu | 720 / 760 kW (overvoltage) |
| 12.47 kV, DER absorbing 0.3 kvar/kW | 0.0076 pu | 0.0076 pu | 900 / 850 kW |
| 4.16 kV, DER absorbing 0.3 kvar/kW | 0.1256 pu | 0.0248 pu | 720 / 850 kW |

At every exporting point the screen's maximum voltage is at or above AC, so on this feeder the screen is conservative for overvoltage. The reactive-absorption rows mainly show a scope gap: the screen has no DER reactive term.

**Convergence limits.** Newton from a flat start converges through 184,000 kW of DER export at 12.47 kV (maximum voltage 1.907 pu) and 20,000 kW at 4.16 kV (1.883 pu), scanning in 1 MW steps. Those points are mathematically solved and physically meaningless, which is why the lab checks limits on every converged point rather than trusting convergence. Near the boundary the solver is erratic: in a 21-point probe of the last 1 MW interval, 14 points converge at 12.47 kV, 8 of them to a second, low-voltage solution. Scaling load with no DER, Newton converges up to 86.22 times the base snapshot at 12.47 kV and 9.59 times at 4.16 kV, ending near 0.45 pu minimum voltage (approach to voltage collapse). These boundaries are located on the scanned path; convergence need not be monotone, so they are not proofs about every smaller case.

## Honest limits of this validation

- The matched reference is the repository's own Newton-Raphson solver, checked against an independent Gauss-Seidel solver, a branch-by-branch balance check and the DC limit. It is not a comparison against OpenDSS or another external engine on the same feeder. The IEEE 13-node OpenDSS run is an external, unbalanced reference on a *different* network, so it shows the workflow works on a published feeder but does not validate the synthetic feeder's numbers.
- Everything is balanced positive-sequence except the OpenDSS benchmark: no phase unbalance, transformers, regulators, capacitor controls or Q limits in the in-repo solver; constant-power loads; one snapshot with no time-series coincidence; apparent-power ratings, not ampacity.
- The flexible-interconnection LP has no AC network. Comparing its dynamic envelope against an AC feeder simulation, adding forecast uncertainty and phase-specific constraints are worthwhile extensions but are not part of these acceptance criteria.
- All feeder and profile data are synthetic and not calibrated to any utility. No result here is a hosting-capacity value, an interconnection study or a utility-grade planning analysis.

## How to reproduce

```bash
cd projects/power-systems/ac-power-flow-newton
python -m pip install -r requirements.txt
python run.py && python run.py --v-base-kv 4.16 --step-kw 10
python validation.py
python -m unittest discover -s . -p "test_*.py" -v
```

`make test` runs every lab's tests; the IEEE 13-node workflow can be started from the Actions tab (`workflow_dispatch`).
