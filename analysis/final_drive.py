"""0-75 m acceleration vs final-drive ratio (re-analysis of the drivetrain report's Table 5).

Point-mass model: EMRAX 228 peak torque 220 Nm to 6500 rpm, 80 kW accumulator cap
(FSAE EV rule) through 0.95 x 0.95 battery->inverter->motor, chain efficiency 0.97,
rear-axle traction limit with longitudinal load transfer, aero drag and rolling resistance.

    python analysis/final_drive.py
"""
import numpy as np

m, r, eta, T_PEAK, RPM_MAX = 300.0, 0.22, 0.97, 220.0, 6500.0   # r from the 440 mm tyre in the drivetrain report
g, rho = 9.81, 1.2
REPORT_T75 = {3.0: 3.58, 3.5: 3.24, 4.0: 2.47, 4.5: 1.95, 5.0: 1.58, 5.5: 1.31, 6.0: 1.10}


def t75(GR, power_cap=80e3, mu=1.4, wd=0.55, h=0.30, L=1.55, CdA=1.1, crr=0.015, dt=1e-4):
    x = v = t = 0.0
    while x < 75:
        wm = v / r * GR
        Tm = 0.0 if wm * 60 / (2 * np.pi) >= RPM_MAX else T_PEAK
        if power_cap and wm > 0:
            Tm = min(Tm, power_cap * 0.95 * 0.95 / wm)
        F = Tm * GR * eta / r
        if mu:
            F = min(F, mu * m * g * wd / (1 - mu * h / L))
        F -= 0.5 * rho * CdA * v * v + crr * m * g
        v += F / m * dt; x += v * dt; t += dt
    return t


if __name__ == "__main__":
    print(" GR  report | ideal (no drag/caps) | +80 kW cap | +traction mu=1.4 | v_max km/h | wheel force kN")
    for GR, tr in REPORT_T75.items():
        ideal = t75(GR, power_cap=None, mu=None, CdA=0, crr=0)
        cap = t75(GR, mu=None)
        full = t75(GR)
        vmax = RPM_MAX * 2 * np.pi / 60 * r / GR * 3.6
        print(f"{GR:4.1f}  {tr:5.2f}  |   {ideal:5.2f}              |   {cap:5.2f}    |   {full:5.2f}          |  {vmax:5.0f}     | {T_PEAK*GR/r/1e3:5.2f}")
