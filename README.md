# FSAE EV drivetrain & cooling — Tec Racing (Tec de Monterrey)

This repo documents the design of the electric powertrain for Tec Racing's Formula SAE car, which I did as **Powertrain Lead**. It covers the choice of motor and inverter, the single-speed chain transmission, and the liquid cooling loop. The content and figures are taken from the team's design reports: the *FSAE EV Drivetrain Design Report* (v2.0, 2026) and the *Cooling System Final Documentation* (2025).

The cooling system was co-designed with **Alfredo Almaguer**, who co-authored the cooling documentation and ran the ANSYS Fluent radiator simulations.

<p align="center"><img src="figures/cooling_in_chassis.png" width="620" alt="Cooling system integrated in the chassis CAD"></p>

---

## 1. Powertrain selection

| Item | Choice | Basis |
|---|---|---|
| Motor | **EMRAX 228** (220 Nm, 124 kW peak, 13.5 kg, 6500 rpm) | Weighted decision matrix against the AXF275: 4.25 vs 3.90. The AXF275 is more efficient but weighs 24 kg |
| Inverter | DTI HV-550 | Up to 800 V DC input |
| Accumulator | 511.2 V nominal, 596.4 V max | Below the inverter's limit |

## 2. Transmission

### Final-drive ratio
The candidate ratios were compared at T_motor = 220 Nm, m = 300 kg, D_tyre = 440 mm and η = 0.97:

| GR | T_wheel (Nm) | t 0–75 m (s) | v_max (km/h) |
|---|---|---|---|
| 3.0 | 641 | 3.58 | 178 |
| 3.5 | 748 | 3.24 | 153 |
| **4.0 (selected)** | **855** | **2.47** | **134** |
| 4.5 | 961 | 1.95 | 119 |
| 5.0 | 1067 | 1.58 | 107 |

GR 4.0 was chosen for three reasons:
- **Endurance and efficiency:** 425 points, more than half the dynamic score. At this ratio the EMRAX stays in its constant-torque zone (< 5500 rpm) across the whole endurance speed range.
- **Acceleration:** competitive, at 2.47 s for 0–75 m.
- **Top speed:** 134 km/h, so the motor is never rpm-limited in any dynamic event.

### Hardware
- **Chain:** single-speed **ISO 10B-1** (15 kN breaking load, service factor K = 2) with **12:48 sprockets**. The driven sprocket's OD is 251.7 mm, leaving 38.3 mm of clearance to the 290 mm packaging limit.
- **Tensioning:** eccentric differential mount.
- **Driveline:** Drexler FSAE differential, with RCV half-shafts and CV/tripod joints.

<p align="center"><img src="figures/drivetrain_assembly.png" width="620" alt="Drivetrain assembly: EMRAX 228, chain, Drexler differential, RCV half-shafts"></p>

### Structural analysis (ANSYS)
| Part | Analysis | Result |
|---|---|---|
| Motor shaft, Ø29 mm AISI 4130 | Von Mises + modified-Goodman fatigue at 10⁶ cycles, mesh-convergence study (0.5 → 0.2 mm) | σ_vM **142.17 MPa**, fatigue FoS **1.31** |
| Sprocket adapter | Static, 220 Nm × 4 = 880 Nm | FoS **11.73** |
| Motor mount, electrical side | Static FEA | FoS **2.78** |
| Motor mount, shaft side | Topology optimisation (retain 60 % of mass), then re-analysis | **674.7 g → 404.8 g (−40 %)**, FoS 2.30 → 2.25 |
| Eccentric differential mount | Static, 9.73 kN | FoS **5.27** |

<p align="center">
<img src="figures/motor_shaft_von_mises.png" width="400" alt="Motor shaft von Mises stress, max 142.17 MPa">
<img src="figures/optimised_mount_von_mises.png" width="420" alt="Topology-optimised motor mount, max 124.3 MPa">
</p>

---

## 3. Cooling system

### 3.1 Cooling load
The load assumes that all motor and inverter losses become heat, with a **safety factor of 1.5** applied.

- **Motor.** The EMRAX 228 efficiency map was digitised with WebPlotDigitizer and fitted in MATLAB Curve Fitter with a 5th-order polynomial surface, η_m(rpm, τ), R² = 0.9424.
- **Controller.** The DTI HV-550 loss table was fitted with a 2nd-order surface, (1 − η_c)P_c = f(I_c, V_c), R² = 0.9996.
- **Total load.** The motor and controller are combined as a function of torque and speed only. This assumes the controller's input power just feeds the motor, and the controller voltage is held constant:

  Q̇_CL = 1.5 · (τω / η_m) · (1 − η_m + (1 − η_c) / η_c)

<p align="center">
<img src="figures/cooling_load_motor.png" width="290" alt="Cooling load due to the motor">
<img src="figures/cooling_load_controller.png" width="290" alt="Cooling load due to the controller">
<img src="figures/cooling_load_total.png" width="290" alt="Total cooling load">
</p>

### 3.2 Radiator model (ε-NTU)
- **Method:** the effectiveness–NTU method for a crossflow exchanger with both fluids unmixed. The air side dominates, with a fin surface efficiency of η = 0.8.
- **Air-side heat transfer:** Nusselt correlation Nu = 0.193 Re^0.618 Pr^1/3, based on the flat-tube hydraulic diameter **D_H ≈ 3.6 mm** (a = 0.475 in, r = 0.04 in).
- **Radiator geometry:** based on a Mishimoto braced dirt-bike radiator (Kawasaki KX450F), modelled in SolidWorks with left and right configurations. The CAD gives an air-side area of **A ≈ 1.35 m²** per radiator.
- **Air speed:** V_a = √((0.7 V_car)² + V_f²), where 0.7 V_car is the ram air and **V_f = 3 m/s** comes from a 5 in puller fan behind the core.
- **Operating conditions:**
  - Vehicle speed from motor rpm via G = 4 and D_wheel = 0.46 m.
  - Water at 19 L/min; air at 30 °C.
  - Two radiators in series, inclined at **27°**.

<p align="center">
<img src="figures/radiator_fan_cad.png" width="300" alt="Radiator CAD with puller fan">
</p>

### 3.3 Thermal results
The design had to meet two benchmarks: **coolant entering the motor stays below 50 °C**, and **the radiators' cooling potential exceeds the powertrain cooling load**.

**Outlet temperature and cooling potential vs vehicle speed.** Across most operating conditions the outlet temperature stays below 50 °C. The cooling potential exceeds the required load over a wide speed range.

<p align="center"><img src="figures/outlet_temp_and_cooling_potential.png" width="820" alt="Outlet temperature and cooling potential vs vehicle speed"></p>

<p align="center"><img src="figures/outlet_temp_and_potential_surfaces.png" width="760" alt="Outlet temperature and cooling potential surfaces"></p>

**Thermal balance** (ΔQ = Q̇_load − Q̇_cooling) at inlet temperatures of 35, 45 and 55 °C. Blue regions are thermally sustainable; red regions are where the load exceeds the radiator capacity. The margin shrinks at higher inlet temperatures and low speeds, but most of the envelope stays sustainable.

<p align="center"><img src="figures/thermal_balance.png" width="880" alt="Thermal balance maps"></p>

**Loop simulation (motor → controller → radiator 1 → radiator 2)** at 4500 rpm and 150 Nm (97 km/h). The coolant converges to an **equilibrium of about 47 °C**, below the 50 °C benchmark.

<p align="center"><img src="figures/cooling_cycles_27deg.png" width="620" alt="Cooling cycles at 27 degrees"></p>

**Radiator inclination.** Mounting both radiators at 0° gives a lower equilibrium temperature, which amounts to excess cooling capacity at the cost of more frontal area and drag. **27°** was chosen as the compromise between thermal performance and aerodynamic efficiency.

<p align="center"><img src="figures/cooling_cycles_0deg.png" width="620" alt="Cooling cycles at 0 degrees"></p>

### 3.4 CFD (ANSYS Fluent)
- **Model:** a simplified radiator core (inlet and outlet manifolds plus flat tubes) built in SpaceClaim and meshed at 3.7 M cells.
- **Solver settings:** realizable k-ε with heat transfer, water with aluminium solids, 19 L/min at the inlet, and gravity included.
- **Results:** the coolant cools from **50 °C to 47.05 °C** across the radiator. The report concludes this agrees with the NTU model, which validates it for quick parametric studies.
- **Pressure:** the pressure drop is small (≈ 115 Pa), so the radiator is considered negligible as a hydraulic restriction.

<p align="center">
<img src="figures/radiator_cfd_geometry.png" width="200" alt="Simplified radiator CFD geometry">
<img src="figures/cfd_temperature_contours.png" width="430" alt="Fluent temperature contours">
</p>
<p align="center"><img src="figures/cfd_pressure_contours.png" width="430" alt="Fluent pressure contours"></p>

### 3.5 Hydraulics and pump selection
- **System resistance:** the EMRAX 228 (logarithmic model) plus the DTI HV-550 (manufacturer data, cubic interpolation), in series.
- **Pump comparison:** plotted against the Pierburg CWA150 and EBP40 curves. The CWA150 gives a stable operating point near **19 L/min**, while the EBP40 runs close to its limits.
- **Final configuration:** **two CWA150 pumps**, which leaves hydraulic margin.

<p align="center"><img src="figures/pump_curves.png" width="600" alt="Component pressure drops and pump curves"></p>

### 3.6 Routing and integration
- **Loop order:** **Radiator 1 → Motor → Controller → Radiator 2 → Pump 1 → Pump 2 → Catch can**.
- **Motor position:** placed right after radiator 1, so the coldest coolant reaches the most temperature-sensitive component.
- **Catch can:** at the highest point of the circuit so it can purge air, and below the driver's shoulder height as the rules require.
- **Bill of materials:** two Mishimoto radiators, two Pierburg CWA150 pumps (Tecomotive), two 5 in fans, a 1 qt catch can, plus McMaster-Carr hoses, adapters and clamps. Total **≈ 1,758.8 USD**.

<p align="center"><img src="figures/cooling_routing_cad.png" width="520" alt="Cooling routing CAD"></p>

**Future work** (from the report):
- Sidepods designed for airflow through the radiators.
- A single-radiator layout to save weight.
- CFD at different airflow incidence angles and under transient conditions.

---

## Code
[`original/cooling_ntu_original.py`](original/cooling_ntu_original.py) is the Python model behind every cooling chart above: the efficiency and loss polynomials, the cooling-load surfaces, the ε-NTU radiator model, the loop cycle simulation and the pressure-drop/pump curves. The raw digitised data it was fitted to is in [`data/`](data).

```bash
pip install numpy scipy matplotlib
python original/cooling_ntu_original.py
```

**Stack:** Python (NumPy, SciPy, Matplotlib), MATLAB Curve Fitter, WebPlotDigitizer, SolidWorks, ANSYS Mechanical / Fluent / SpaceClaim.

*Team: Tec Racing FSAE, Tec de Monterrey. I was Powertrain Lead (transmission and cooling), then Team Lead from April 2025 to June 2026.*
