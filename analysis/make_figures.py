"""Regenerate every chart in figures/.   python analysis/make_figures.py"""
from dataclasses import replace
import pathlib, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from cooling_model import Params, radiator, cooling_load, motor_inlet_equilibrium
import pump_operating_point as pump
from final_drive import t75, REPORT_T75

OUT = pathlib.Path(__file__).resolve().parent.parent / "figures"
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e0"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "lines.linewidth": 2,
                     "legend.frameon": False, "axes.titleweight": "bold", "axes.titlecolor": INK,
                     "axes.titlesize": 11, "axes.titlelocation": "left", "figure.dpi": 150})
P = Params(); PH = replace(P, nusselt="hilpert")

def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name, facecolor="white"); plt.close(fig)

# 1. Equilibrium map ---------------------------------------------------------------
v = np.linspace(10, 100, 91); tq = np.linspace(60, 200, 71); V, TQ = np.meshgrid(v, tq)
T = motor_inlet_equilibrium(V, TQ, P)[0]; PB = cooling_load(V, TQ, P)[1]
cmap = LinearSegmentedColormap.from_list("seq", ["#e8f1fc", "#9cc3ee", "#2a78d6", "#123f78"])
fig, ax = plt.subplots(figsize=(7, 4.4)); ax.grid(False)
im = ax.pcolormesh(V, TQ, T, cmap=cmap, shading="auto", vmin=35, vmax=60)
cs = ax.contour(V, TQ, T, levels=[50], colors=INK, linewidths=2)
ax.clabel(cs, fmt="50 °C limit", fontsize=9)
ax.contourf(V, TQ, PB, levels=[80e3, 1e9], colors="none", hatches=["////"])
ax.contour(V, TQ, PB, levels=[80e3], colors=S2, linewidths=2, linestyles="--")
ax.text(97, 196, "battery power > 80 kW\n(not reachable under FSAE EV rules)", ha="right", va="top", fontsize=8.5, color=INK,
        bbox=dict(fc="white", ec="none", alpha=0.85))
ax.plot(97.0, 150, "o", ms=8, mfc="white", mec=INK, mew=2)
ax.annotate("report case\n4500 rpm, 150 Nm → 48.2 °C", (97, 150), (62, 92), fontsize=8.5, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK2, lw=1))
fig.colorbar(im, ax=ax, label="motor-inlet coolant [°C]")
ax.set(xlabel="vehicle speed [km/h]", ylabel="motor torque [Nm]",
       title="Equilibrium motor-inlet temperature\nSF 1.5 · 27° · 19 L/min · 30 °C ambient")
save(fig, "equilibrium_map.png")

# 2. Reynolds range vs correlation validity ----------------------------------------
s = np.linspace(0, 100, 201)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
a1.axhspan(4000, 6000, color=S3, alpha=0.12, lw=0); a1.text(3, 4250, "range where 0.193 Re^0.618 is valid", fontsize=8.5, color=INK2)
a1.plot(s, radiator(s, P)["Re"], color=S1); a1.set(ylim=(0, 5000), xlabel="vehicle speed [km/h]", ylabel="air-side Re (D_h = 3.56 mm)",
                                                  title="Model Reynolds number vs correlation range")
a2.plot(s, radiator(s, P)["UA"], color=S1, label="report: 0.193 Re^0.618")
a2.plot(s, radiator(s, PH)["UA"], color=S2, ls="--", label="Hilpert, correct branch (0.683 Re^0.466 < 4000)")
a2.set(xlabel="vehicle speed [km/h]", ylabel="UA per radiator [W/K]", title="Effect on radiator conductance", ylim=(0, None))
a2.legend(loc="lower right", fontsize=8.5)
save(fig, "reynolds_correlation.png")

# 3. Pump operating point -----------------------------------------------------------
q = np.linspace(7, 29, 200)
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.plot(q, pump.system(q), color=INK, label="system: EMRAX (assumed) + DTI HV-550")
ax.plot(q, pump.cwa150(q), color=S1, label="1 × CWA150")
ax.plot(q, 2 * pump.cwa150(q), color=S2, label="2 × CWA150 in series")
for n, c in ((1, S1), (2, S2)):
    qo = pump.brentq(lambda x: n * pump.cwa150(x) - pump.system(x), 7, 29)
    ax.plot(qo, pump.system(qo), "o", ms=8, mfc="white", mec=c, mew=2)
    ax.annotate(f"{qo:.1f} L/min", (qo, float(pump.system(qo))), (8, -14), textcoords="offset points", fontsize=8.5, color=INK)
ax.axvline(19, color=MUTED, ls=":", lw=1.5); ax.text(19.3, 3.6, "19 L/min used\nin thermal model", fontsize=8.5, color=INK2)
ax.set(xlabel="coolant flow [L/min]", ylabel="pressure [bar]", title="Pump vs system curve (curves from the original script)", ylim=(0, 4))
ax.legend(loc="lower right", fontsize=8.5)
save(fig, "pump_operating_point.png")

# 4. 0-75 m vs gear ratio ------------------------------------------------------------
gr = np.array(list(REPORT_T75)); rep = np.array(list(REPORT_T75.values()))
ideal = [t75(g, power_cap=None, mu=None, CdA=0, crr=0) for g in gr]; full = [t75(g) for g in gr]
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.plot(gr, rep, "o-", color=S2, ms=8, mfc="white", mew=2, label="report Table 5")
ax.plot(gr, ideal, "s-", color=MUTED, ms=7, mfc="white", mew=2, label="ideal lower bound (no drag, no caps, 220 Nm)")
ax.plot(gr, full, "o-", color=S1, ms=8, mfc="white", mew=2, label="80 kW cap + traction μ 1.4 + drag")
ax.set(xlabel="final-drive ratio", ylabel="0–75 m time [s]", ylim=(0, 5), title="Acceleration time vs final drive")
ax.legend(loc="lower left", fontsize=8.5)
save(fig, "t75_vs_gear_ratio.png")

# 5. Cooling potential vs load (Fig. 20 right, radiator inlet 50 C) ----------------------
def potential(s, p, tin=50.0):
    k = radiator(s, p)["k"]; Cw = radiator(s, p)["Cw"]
    return Cw * (tin - p.t_air) * (1 - (1 - k) ** 2)
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.plot(s, potential(s, P) / 1e3, color=S1, label="cooling potential, report correlation")
ax.plot(s, potential(s, PH) / 1e3, color=S1, ls="--", label="cooling potential, Hilpert branch")
for t, lw in ((130, 1.2), (150, 1.6), (170, 2.0)):
    ax.plot(s, cooling_load(s, t, P)[0] / 1e3, color=INK2, lw=lw)
    ax.text(101, cooling_load(100, t, P)[0] / 1e3, f"load {t} Nm", fontsize=8.5, color=INK2, va="center")
ax.set(xlim=(0, 118), xlabel="vehicle speed [km/h]", ylabel="heat [kW]",
       title="Cooling potential (2 radiators, 50 °C inlet)\nvs cooling load with SF 1.5")
ax.legend(loc="upper left", fontsize=8.5)
save(fig, "cooling_potential_vs_load.png")
print("figures written to", OUT)
