"""
Cooling-system model for the Tec Racing FSAE EV (EMRAX 228 + DTI HV-550),
ported from original/cooling_ntu_original.py and extended with switches for
the re-analysis. With the defaults it reproduces the report's figures exactly.

    python analysis/cooling_model.py
"""
from dataclasses import dataclass, replace
import numpy as np

# --- Heat sources -------------------------------------------------------------
# EMRAX 228 efficiency: 5th-order surface fitted to the digitised datasheet map.
# x = (rpm - 2952)/1499, y = (torque - 135.7)/77.09  (R^2 = 0.9424)
_ETA = {(0, 0): 0.9566, (1, 0): -0.0055, (0, 1): -0.0192, (2, 0): 0.0098, (1, 1): -0.0109,
        (0, 2): -0.0048, (3, 0): 0.0092, (2, 1): 0.0013, (1, 2): 0.0007, (0, 3): 0.0282,
        (4, 0): -0.0115, (3, 1): 0.0099, (2, 2): -0.0050, (1, 3): 0.0053, (0, 4): -0.0114,
        (5, 0): -0.0021, (4, 1): 0.0005, (3, 2): -0.0040, (2, 3): 0.0038, (1, 4): -0.0009,
        (0, 5): -0.0086}
# DTI HV-550 losses [W] = f(current A, voltage V): 2nd-order fit to datasheet table
_CTRL = {(0, 0): 169.0917, (1, 0): 0.5330, (0, 1): -0.4923, (2, 0): 0.0030, (1, 1): 0.0062, (0, 2): 0.0004}


def eta_motor(rpm, torque):
    x, y = (np.asarray(rpm) - 2952) / 1499, (np.asarray(torque) - 135.7) / 77.09
    return sum(c * x**i * y**j for (i, j), c in _ETA.items())


def ctrl_loss(current, voltage):
    return sum(c * current**i * voltage**j for (i, j), c in _CTRL.items())


# --- Parameters ---------------------------------------------------------------
@dataclass(frozen=True)
class Params:
    theta_deg: float = 27.0      # radiator inclination
    flow_lpm: float = 19.0       # coolant flow
    sf: float = 1.5              # safety factor on cooling load
    eta_c: float | None = 0.98   # constant controller efficiency; None -> DTI loss fit
    v_bus: float = 511.2         # only used when eta_c is None (accumulator nominal)
    nusselt: str = "report"      # "report": 0.193 Re^0.618 everywhere; "hilpert": correct Re branch
    gear: float = 4.0
    d_wheel: float = 0.4572      # [m] as in the script (doc: 0.46 m, drivetrain report: 0.44 m)
    t_air: float = 30.0          # ambient [C]
    area_air: float = 1.35       # air-side area per radiator from CAD [m^2]
    eta_fin: float = 0.8
    face: tuple = (0.30, 0.15)   # radiator core L x H [m]
    fan_speed: float = 3.0       # [m/s] fan-induced air speed
    ram: float = 0.7             # fraction of car speed reaching the core


# Flat-tube hydraulic diameter as in the script (a = 0.475 in, r = 0.04 in)
D_H = 4 * (4 * 0.04 * 0.475 + np.pi * 0.04**2) / (4 * 0.475 + 4 * 0.04 + 2 * np.pi * 0.04) * 0.0254
MU_A, CP_A, K_A = 18.6e-6, 1006.0, 0.025
RHO_W, CP_W = 990.0, 4050.0
PR_A = MU_A * CP_A / K_A


def rpm_per_kmh(p=Params()):
    return (60 / 3.6) * p.gear / (np.pi * p.d_wheel)


def radiator(v_kmh, p=Params()):
    """Single-radiator air-side model. Returns dict with Re, UA, C_air, C_w, eps, k=eps*Cmin/Cw."""
    th = np.radians(p.theta_deg)
    rho_a = 101.35 / (0.287 * (p.t_air + 273))
    va = np.sqrt((p.ram * v_kmh / 3.6) ** 2 + p.fan_speed**2)
    Re = rho_a * va * D_H / MU_A
    if p.nusselt == "report":
        Nu = 0.193 * Re**0.618
    else:  # Hilpert (1933) / Incropera Table 7.2 branches
        Nu = np.where(Re < 4000, 0.683 * Re**0.466, 0.193 * Re**0.618)
    Nu = Nu * PR_A ** (1 / 3)
    UA = p.eta_fin * K_A * Nu / D_H * p.area_air * np.cos(th)   # script scales wetted area by cos(theta)
    Ca = rho_a * p.face[0] * p.face[1] * np.cos(th) * va * CP_A
    Cw = RHO_W * p.flow_lpm / 60000 * CP_W
    Cmin, Cmax = np.minimum(Ca, Cw), np.maximum(Ca, Cw)
    Cr, NTU = Cmin / Cmax, UA / Cmin
    eps = 1 - np.exp(NTU**0.22 / Cr * (np.exp(-Cr * NTU**0.78) - 1))   # crossflow, both unmixed
    return dict(va=va, Re=Re, UA=UA, Ca=Ca, Cw=Cw, eps=eps, k=eps * Cmin / Cw)


def cooling_load(v_kmh, torque, p=Params()):
    """Heat into the coolant [W] (with safety factor) and battery power [W]."""
    rpm = v_kmh * rpm_per_kmh(p)
    P = torque * rpm * 2 * np.pi / 60
    em = eta_motor(rpm, torque)
    if p.eta_c is not None:
        Q = P / em * (1 / p.eta_c - em)
        P_batt = P / em / p.eta_c
    else:
        I = P / em / p.v_bus
        loss_c = ctrl_loss(I, p.v_bus)
        Q = P * (1 / em - 1) + loss_c
        P_batt = P / em + loss_c
    return p.sf * Q, P_batt


def motor_inlet_equilibrium(v_kmh, torque, p=Params()):
    """Steady state of the loop motor -> controller -> rad A -> rad B -> motor.
    Each radiator removes k*(T - T_air); closed form of the report's cycle iteration."""
    Q, _ = cooling_load(v_kmh, torque, p)
    r = radiator(v_kmh, p)
    dT = Q / r["Cw"]
    s = (1 - r["k"]) ** 2
    T_in = p.t_air + dT * s / (1 - s)
    return T_in, T_in + dT          # motor inlet, controller outlet (= hottest point)


if __name__ == "__main__":
    p = Params()
    v = 4500 / rpm_per_kmh(p)
    Tm, Tc = motor_inlet_equilibrium(v, 150)
    print(f"Report case 4500 rpm / 150 Nm ({v:.1f} km/h): motor inlet {Tm:.1f} C, controller outlet {Tc:.1f} C")
    print(f"  0 deg inclination: {motor_inlet_equilibrium(v, 150, replace(p, theta_deg=0))[0]:.1f} C")
    print("\nAir-side Reynolds number (Hilpert 0.193 Re^0.618 valid for Re >= 4000):")
    for s in (0, 20, 50, 80, 100):
        r, rh = radiator(s), radiator(s, replace(p, nusselt="hilpert"))
        print(f"  {s:3d} km/h  Re = {r['Re']:5.0f}   UA report {r['UA']:5.0f} W/K   UA hilpert {rh['UA']:5.0f} W/K")
    print("\nController heat at 70 kW shaft power: eta_c=0.98 vs DTI fit @ 511 V")
    rpm = 4500; tq = 70e3 / (rpm * 2 * np.pi / 60); vv = rpm / rpm_per_kmh(p)
    q1 = cooling_load(vv, tq, replace(p, sf=1))[0]; q2 = cooling_load(vv, tq, replace(p, sf=1, eta_c=None))[0]
    print(f"  total heat {q1/1e3:.2f} kW vs {q2/1e3:.2f} kW")
    print("\nMotor-inlet equilibrium [C]  (report model; * = battery power > 80 kW)")
    taus = (80, 110, 130, 150, 170)
    print("km/h " + "".join(f"{t:>8}" for t in taus))
    for s in (20, 40, 60, 80, 100):
        cells = ""
        for t in taus:
            T = motor_inlet_equilibrium(s, t)[0]; Pb = cooling_load(s, t)[1]
            cells += f"{T:7.1f}{'*' if Pb > 80e3 else ' '}"
        print(f"{s:4d} {cells}")
    print("\nWorst legal point 80 km/h / 170 Nm under different assumptions:")
    for lab, q in [("report", p), ("Hilpert branch", replace(p, nusselt="hilpert")),
                   ("DTI controller fit", replace(p, eta_c=None)), ("SF 1.0", replace(p, sf=1.0))]:
        print(f"  {lab:20s} {motor_inlet_equilibrium(80, 170, q)[0]:5.1f} C")
