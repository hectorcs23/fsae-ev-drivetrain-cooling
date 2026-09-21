"""Re-fit both polynomial surfaces from the raw data and compare with the published coefficients."""
import numpy as np, pandas as pd, pathlib
from cooling_model import eta_motor, ctrl_loss
D = pathlib.Path(__file__).resolve().parent.parent / "data"
r2 = lambda y, p: 1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)

d = pd.read_csv(D / "emrax228_efficiency_digitised.csv")
x, y = (d.rpm - 2952) / 1499, (d.torque_Nm - 135.7) / 77.09
A = np.column_stack([x**i * y**(n - i) for n in range(6) for i in range(n, -1, -1)])
c, *_ = np.linalg.lstsq(A, d.efficiency, rcond=None)
print(f"EMRAX efficiency: refit R2 {r2(d.efficiency, A @ c):.4f}, published coeffs R2 {r2(d.efficiency, eta_motor(d.rpm, d.torque_Nm)):.4f}")
print(f"  data range: {d.rpm.min():.0f}-{d.rpm.max():.0f} rpm, {d.torque_Nm.min():.0f}-{d.torque_Nm.max():.0f} Nm")

c2 = pd.read_csv(D / "dti_hv550_losses.csv")
print(f"DTI losses: published coeffs R2 {r2(c2.loss_W, ctrl_loss(c2.current_A, c2.voltage_V)):.4f} (report states 0.9996)")
