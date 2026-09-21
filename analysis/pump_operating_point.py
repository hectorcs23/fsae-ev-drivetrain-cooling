"""Pump / system-curve intersection using the curves in the original script.

    python analysis/pump_operating_point.py
"""
import numpy as np
from scipy.interpolate import interp1d
from scipy.optimize import brentq

# DTI HV-550 coolant pressure drop (digitised manufacturer curve) [L/min] -> [bar]
Q_DTI = np.array([7.0, 10.0, 11.5, 12.5, 13.0, 14.0, 14.8, 15.0, 15.5, 16.0, 17.5, 18.5,
                  19.5, 20.0, 21.0, 22.0, 23.5, 24.0, 24.5, 25.0, 25.5, 26.0, 26.5, 29.0])
P_DTI = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2,
                  1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.5])
dti = interp1d(Q_DTI, P_DTI, kind="cubic", fill_value="extrapolate")
emrax = lambda q: 0.4 * np.log(q + 1)          # assumed model in the original script (no source given)
system = lambda q: emrax(q) + dti(q)
cwa150 = interp1d([0, 10, 20, 30], [1.65, 1.70, 1.65, 1.35], fill_value="extrapolate")  # Pierburg CWA150 @13.5 V

if __name__ == "__main__":
    print(f"System dP at 19 L/min: {system(19):.2f} bar")
    for n, lab in ((1, "1 x CWA150"), (2, "2 x CWA150 in series")):
        q = brentq(lambda q: n * cwa150(q) - system(q), 7, 29)
        print(f"{lab:22s} operating point {q:5.1f} L/min at {system(q):.2f} bar")
