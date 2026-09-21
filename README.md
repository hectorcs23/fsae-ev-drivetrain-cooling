# FSAE EV drivetrain & cooling — Tec Racing (Tec de Monterrey)

Design work for the electric powertrain of Tec Racing's Formula SAE car, done as **Powertrain Lead**: motor and inverter selection, the single-speed chain transmission, and the liquid cooling loop. This is followed by an independent **re-analysis** in which I re-ran the original calculations and checked them against the reports. Several of them do not hold up, and the errors are listed below with the corrected numbers.

The cooling system was co-designed with **Alfredo Almaguer**, who is also co-author of the cooling documentation and ran the ANSYS Fluent radiator simulation.

<p align="center"><img src="figures/cooling_in_chassis.png" width="620" alt="Cooling system integrated in the chassis CAD"></p>

---

## 1. Powertrain selection

| Item | Choice | Basis |
|---|---|---|
| Motor | **EMRAX 228** (220 Nm, 124 kW peak, 13.5 kg) | Weighted decision matrix vs. AXF275: 4.25 vs 3.90 |
| Inverter | DTI HV-550 | — |
| Accumulator | 511.2 V nominal, 596.4 V max | — |

## 2. Transmission

The transmission is a single-speed **ISO 10B-1 chain** (15 kN breaking load, service factor K = 2) with **12:48 sprockets, so GR = 4.0**. The driven sprocket has a 251.7 mm OD, under the 290 mm packaging limit. The differential is a Drexler unit, and the half-shafts and CV joints are from RCV.

<p align="center"><img src="figures/drivetrain_assembly.png" width="620" alt="Drivetrain assembly: EMRAX 228, chain, Drexler differential, RCV half-shafts"></p>

| Part | Analysis | Result |
|---|---|---|
| Motor shaft, Ø29 mm AISI 4130 | Von Mises + Goodman fatigue (Shigley ch. 6–7), mesh-convergence study | σ_vM 142.2 MPa, fatigue FoS **1.31** |
| Sprocket adapter | FEA at 880 Nm | FoS 11.73 |
| Motor mounts | FEA; topology optimisation of the shaft-side mount in Ansys (60 % mass retained), mesh-convergence study | min FoS 2.78 (electrical side); shaft-side mount **675 g → 405 g (−40 %)**, FoS 2.30 → 2.25 |
| Eccentric differential mount (chain tensioner) | FEA at 9.73 kN | FoS 5.27 |

<p align="center">
<img src="figures/motor_shaft_von_mises.png" width="400" alt="Motor shaft von Mises stress, max 142.17 MPa">
<img src="figures/optimised_mount_von_mises.png" width="420" alt="Topology-optimised motor mount, max 124.3 MPa">
</p>

## 3. Cooling system

**Method**

- **Heat load.**
  - The EMRAX efficiency map was digitised with WebPlotDigitizer and fitted with a 5th-order surface (R² 0.942).
  - The DTI HV-550 loss table was fitted with a 2nd-order surface (R² 0.999).
  - A safety factor of 1.5 was applied to the load.
- **Radiators.** The ε-NTU method, crossflow with both fluids unmixed, air-side resistance only.
  - Fin efficiency 0.8, Hilpert Nusselt correlation.
  - D_h = 3.56 mm from the flat-tube geometry.
  - Air-side area 1.35 m² per radiator, taken from a SolidWorks model of a KX450F dirt-bike core.
  - Core air speed V_a = √((0.7 V_car)² + (3 m/s fan)²).
- **Layout.**
  - Two radiators at a 27° inclination and two Pierburg CWA150 pumps. The thermal model uses 19 L/min.
  - Routing: Rad 1 → motor → controller → Rad 2 → pumps → catch can.
  - Total BOM ≈ 1,759 USD.
- **CFD.** An ANSYS Fluent conjugate model of the radiator core (3.7 M cells, realizable k-ε).

<p align="center">
<img src="figures/cooling_routing_cad.png" width="420" alt="Cooling routing CAD">
<img src="figures/cfd_temperature_contours.png" width="420" alt="Fluent temperature contours">
</p>

**Reported result:** in the loop simulation at 4500 rpm / 150 Nm, the coolant settles below the 50 °C motor-inlet limit.

---

## 4. Re-analysis

All numbers below come from the scripts in [`analysis/`](analysis). [`cooling_model.py`](analysis/cooling_model.py) is a clean port of the original notebook ([`original/cooling_ntu_original.py`](original/cooling_ntu_original.py)). With default settings it reproduces the report's figures (Fig. 20 and Fig. 23) exactly, so every difference below comes from changing a single assumption, not from a different model.

### What holds up
- **Both curve fits reproduce.** Re-fitting the digitised EMRAX data gives R² = 0.9424, the same as the report. The DTI fit gives R² = 0.9993 against the stated 0.9996.
- **The design point is below the limit.** At 4500 rpm and 150 Nm (97 km/h), the equilibrium motor-inlet temperature is **48.2 °C**. The report quotes ≈ 47 °C, but its own Fig. 23 converges to about 48 °C. The hottest point in the loop is the controller outlet at 54 °C, which is acceptable for the inverter.
- **Several assumptions are conservative:**
  - The load model uses a constant η_c = 0.98. The DTI loss data it was meant to use gives about 0.6–0.7 kW of controller loss at 70 kW, against 1.5 kW from η_c = 0.98. Total heat drops from 4.97 to 4.08 kW (without the SF).
  - The air-side correlation is used outside its valid range, and that also errs on the safe side (see next section).

### What doesn't hold up

**1. The Nusselt correlation is outside its valid range.** The report states that 0.193 Re^0.618 is valid for Re ≥ 4,000. The model's own air-side Re is 670 at standstill and 2,270 at 50 km/h, and only reaches 4,000 at about 92 km/h. Using the correct Hilpert branch below 4,000 (0.683 Re^0.466) raises UA by **+32 % at standstill and +9 % at 50 km/h**. The error is conservative, but the model is being used where the correlation doesn't apply.

<p align="center"><img src="figures/reynolds_correlation.png" width="760" alt="Reynolds number range vs correlation validity"></p>

**2. There are legal operating points above 50 °C.** Across the whole speed × torque envelope:
- With the report's assumptions, **80 km/h at 170 Nm (66 kW, within the 80 kW FSAE EV power cap) reaches 51.1 °C**, or 50.6 °C with the corrected correlation.
- The only points far above the limit need more than 80 kW, so they cannot be reached under the rules.
- With the measured DTI losses in place of η_c = 0.98, the same point comes out at 47.6 °C. So the 50 °C claim depends on the controller-loss assumption, not on the radiator size.

<p align="center"><img src="figures/equilibrium_map.png" width="620" alt="Equilibrium motor-inlet temperature map"></p>

**3. The pump operating point doesn't match.** The report says one CWA150 gives "≈ 19 L/min". On the script's own curves, one pump intersects the system curve at **13.9 L/min** and two pumps in series at **23.9 L/min**. The thermal result is insensitive to this: T_eq is 47.5 °C at 14 L/min and 48.7 °C at 24 L/min. The EMRAX pressure drop (0.4 ln(Q+1) bar) is an assumed model with no source given.

<p align="center"><img src="figures/pump_operating_point.png" width="560" alt="Pump operating point"></p>

**4. The CFD run was not converged, so it can't validate the NTU model.** The Fluent report shows 50 iterations, with continuity at 1.3 × 10⁻², and k, ε and energy all flagged *not converged*. The single-radiator result (50 → 47.05 °C, ΔT 2.95 K) matches NTU only at the high-speed end: NTU gives 0.8 K at standstill and 2.7 K at 100 km/h. The air-side boundary condition is also not documented. The water-side pressure drop (115 Pa) is small enough that calling it negligible is reasonable.

**5. The radiator inclination effect is small and rests on one assumption.** Tilting was modelled by multiplying both the fin area and the frontal area by cos θ. A tilted core keeps the same fin area; what it loses is face velocity. Even under that assumption, 0° vs 27° changes the equilibrium by only **2.2 K** (46.0 vs 48.2 °C), which is less than the report's description of 0° as "significantly lower".

**6. The final-drive table (drivetrain report, Table 5) has errors.**
- The column labelled "Peak accel (m/s²)" is actually wheel force in kN (220 Nm × 4 × 0.97 / 0.22 m = 3.9 kN).
- The quoted 0–75 m times (2.47 s at GR 4, 1.10 s at GR 6) are physically impossible. With no drag, no power cap and no traction limit, the best case at GR 4 is still 3.45 s.
- With the 80 kW cap, μ = 1.4 traction and drag included, t₇₅ ≈ **4.0 s for every ratio from 3.5 to 5.0**. The car is traction-limited, so the ratio choice is really about top speed (135 km/h at GR 4) and motor operating point. That still supports GR = 4.

<p align="center"><img src="figures/t75_vs_gear_ratio.png" width="560" alt="0-75 m time vs gear ratio"></p>

**7. Smaller inconsistencies:**
- The tyre diameter is 0.4572 m in the cooling script, 0.46 m in the cooling doc and 0.44 m in the drivetrain report.
- The hose head-loss calculation uses 15.3 L/min instead of 19.
- In the air-side porous-jump calculation, α = 10⁶ is labelled 1/m² but used as a permeability, so the viscous term drops out.

---

## Limitations of this re-analysis
- It re-runs the team's models and changes one assumption at a time. It is not new test data. The car's cooling loop has not been instrumented, and nothing here replaces a coolant-temperature log from an endurance run.
- The full-torque, steady-state points on the map represent sustained load, which an endurance lap does not produce. The results are an upper bound, not a prediction of lap temperatures.
- The acceleration model is a point mass: fixed μ, no tyre load sensitivity, no launch-control behaviour. Mass, CdA and CG height are estimates (see [`final_drive.py`](analysis/final_drive.py)).

## Reproduce
```bash
pip install numpy scipy pandas matplotlib
cd analysis
python cooling_model.py          # equilibrium, Re range, controller-loss comparison
python fit_check.py              # re-fits both polynomial surfaces
python pump_operating_point.py   # pump / system intersection
python final_drive.py            # 0–75 m vs gear ratio
python make_figures.py           # regenerates figures/
```

## Repository layout
```
analysis/   re-analysis scripts (Python)
data/       digitised EMRAX 228 efficiency map, DTI HV-550 loss table
original/   original cooling notebook (exported), kept unmodified for reference
figures/    CAD renders, Fluent contours, generated charts
```

**Stack:** Python (NumPy, SciPy, pandas, Matplotlib), MATLAB Curve Fitter, WebPlotDigitizer, SolidWorks, ANSYS Mechanical / Fluent / SpaceClaim.

*Team: Tec Racing FSAE, Tec de Monterrey. I was Powertrain Lead (transmission and cooling), then Team Lead from April 2025 to June 2026.*
