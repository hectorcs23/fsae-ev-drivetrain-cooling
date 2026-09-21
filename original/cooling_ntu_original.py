# -*- coding: utf-8 -*-
"""CopiaCodigoFinalCoolingSystem.ipynb

Original notebook exported to .py (Tec Racing FSAE cooling system, 2025).


**Librerías**
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.cm import ScalarMappable
from matplotlib.colors import TwoSlopeNorm

"""**Polinomio de orden 5 para calcular la eficiencia (%) del motor en función del torque (x)(Nm) y la velocidad angular (y)(rpm)**"""

def eficiencia(omega, tau):
    # Coeficientes
    coeficientes = {
        (0, 0): 0.9566,  (1, 0): -0.0055, (0, 1): -0.0192,
        (2, 0): 0.0098,  (1, 1): -0.0109, (0, 2): -0.0048,
        (3, 0): 0.0092,  (2, 1): 0.0013,  (1, 2): 0.0007, (0, 3): 0.0282,
        (4, 0): -0.0115, (3, 1): 0.0099,  (2, 2): -0.0050, (1, 3): 0.0053, (0, 4): -0.0114,
        (5, 0): -0.0021, (4, 1): 0.0005,  (3, 2): -0.0040, (2, 3): 0.0038, (1, 4): -0.0009, (0, 5): -0.0086
    }

    # Normalización
    x = (omega - 2952) / 1499
    y = (tau - 135.7) / 77.09

    # Evaluar el polinomio
    f = 0
    for (i, j), c in coeficientes.items():
        f += c * (x ** i) * (y ** j)
    return f

"""**Polinomio de orden 2 para calcular la disipación del controlador(W) en función de corriente (x)(A) y voltaje (y)(V) de entrada**"""

def disip_ctrl(I,V):
  # Coeficientes
  coeficientes = {
      (0,0): 169.0917,   (1,0): 0.5330,   (0,1): -0.4923,
      (2,0): 0.0030,     (1,1): 0.0062,   (0,2): 0.0004
  }

  # Evaluar el polinomio
  f = 0
  for (i, j), c in coeficientes.items():
    f += c * (I ** i) * (V ** j)
  return f

"""**Cálculo para eficiencia y cooling load para algunas parámetros cualesquiera**"""

# Parámetros
v_ang = 2500 # rpm
torque = 150 # Nm
corriente = 140 # A
voltaje = 300 # V

# Cálculos
P = (v_ang * 2 * np.pi / 60) * torque
eta = eficiencia(v_ang, torque)
fs = 1.5

CL_m = fs * (1 - eta) / eta * P
CL_c = fs * disip_ctrl(corriente, voltaje)

CL = CL_m + CL_c

# Imprimir resultados
print(f"Eficiencia del motor: {eta*100:.2f} %")
print(f"Eficiencia del controlador: {100*(1 - CL_c/(corriente*voltaje)):.2f} %")

print(f"\nCooling Load Debido al Motor (sin considerar factor de seguridad): {CL_m/(fs*1000):.2f} kW")
print(f"Cooling Load Debido al Controlador (sin considerar factor de seguridad): {CL_c/(fs*1000):.2f} kW")
print(f"Cooling Load Total (sin considerar factor de seguridad): {CL/(fs*1000):.2f} kW")

print(f"\nCooling Load Debido al Controlador (considerando factor de seguridad): {CL_c/1000:.2f} kW")
print(f"Cooling Load Debido al Motor (considerando factor de seguridad): {CL_m/1000:.2f} kW")
print(f"Cooling Load Total (considerando factor de seguridad): {CL/1000:.2f} kW")

"""**Gráfica del cooling load debido al motor**"""

# Parámetros
v_ang = np.linspace(0, 3500, 200)
torque = np.linspace(0, 200, 200)
Omega, Tau = np.meshgrid(v_ang, torque)

# Cálculos
P = (Omega * 2 * np.pi / 60) * Tau
eta = eficiencia(Omega, Tau)
fs = 1.5

CL_m = fs * (1 - eta) / eta * P / 1000

# Graficar
fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')
surf = ax.plot_surface(Omega, Tau, CL_m, cmap='viridis', edgecolor='none')

ax.set_xlabel('Angular velocity [rpm]')
ax.set_ylabel('Torque [Nm]')
ax.set_zlabel('Cooling Load [kW]')

ax.set_title('Cooling Load due to the motor')
fig.colorbar(surf, shrink=0.5, aspect=10)

ax.view_init(elev=30, azim=255)
plt.show()

"""**Gráfica del Cooling Load debida al controlador**"""

# Parámetros
corriente = np.linspace(100, 600, 200)
voltaje = np.linspace(200, 600, 200)
I, V = np.meshgrid(corriente, voltaje)

# Cálculos

fs = 1.5
CL_c = fs * disip_ctrl(I,V) / 1000

# Graficar
fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')
surf = ax.plot_surface(I, V, CL_c, cmap='viridis', edgecolor='none')

ax.set_xlabel('Current [A]')
ax.set_ylabel('Voltage [V]')
ax.set_zlabel('Cooling Load [kW]')

ax.set_title('Cooling Load due to the controller')
fig.colorbar(surf, shrink=0.5, aspect=10)

ax.view_init(elev=30, azim=255)
plt.show()

"""**Gráfica del Cooling Load Total en función del torque y la velocidad angular**"""

# Parámetros
v_ang = np.linspace(0, 3500, 200)
torque = np.linspace(0, 180, 180)
Omega, Tau = np.meshgrid(v_ang, torque)

Voltaje = 300

# Cálculos
P = (Omega * 2 * np.pi / 60) * Tau
eta_m = eficiencia(Omega, Tau)
fs = 1.5
eta_c = 0.98

CL = fs * Tau * Omega * 2 * np.pi / 60 / eta_m *(1 - eta_m + 1 / eta_c - 1) / 1000

# Graficar
fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')
surf = ax.plot_surface(Omega, Tau, CL, cmap='viridis', edgecolor='none')

ax.set_xlabel('Angular Speed [rpm]')
ax.set_ylabel('Torque [Nm]')
ax.set_zlabel('Cooling Load [kW]')

ax.set_title('Cooling Load as a function of torque and angular speed')
fig.colorbar(surf, shrink=0.5, aspect=10)

ax.view_init(elev=30, azim=255)
plt.show()

"""**Parámetros principales para las siguiente gráficas de cooling**"""

# Parámetros del radiador
L_rad = 0.30                        # Largo del radiador [m]
H_rad = 0.15                        # Altura del radiador [m]
d_h = 4 * (4 * 0.04 * 0.475 + np.pi * 0.04**2) / (4 * 0.475 + 4 * 0.04 + 2 * np.pi * 0.04) * 0.0254 # Diametro hidraúlico [m]
theta = 27 * np.pi / 180            # Ángulo de inclinación de los radiadores [°]
A_0 = 1.35 * np.cos(theta)          # Área total en contacto con el aire [m^2]

eta_0 = 0.8                         # Efiencia de superficie de las fins

# Parámetros de operación
T_set = 50.0                        # [°C] setpoint de T_out para el motor
D_wheel = 0.4572                    # Diámetro de la llanta [m]
gear_ratio = 4                      # Relación de engranajes
RPM_PER_KMH = (60/3.6) * gear_ratio / (np.pi * D_wheel)       # [rpm por (km/h)]

fs   = 1.5                          # factor de seguridad del cooling load
eta_c = 0.98                        # eficiencia del controlador

# Valores para el agua (50°C)
f_w = 19                            # Caudal [L/min]
t_i_w = 50                          # Temperatura de entrada [°C]

"""**Cálculo de la Temperatura de Salida del Líquido Refrigerante Para Unas Condiciones Dadas Mediante NTU-Method**"""

# Funciones
def Pr(mu, c_p, k): # Número de Prandtl
  return mu * c_p / k

def Re(rho, u, L, mu): # Número de Reynolds
  return rho * u * L / mu

def Nu_a(Re, Pr): # Número de Nusselt Aire
  return 0.193 * Re**(0.618) * Pr**(1/3)

def V_a(V_C): # Velocidad del aire como función de la velocidad del carro
  return ((0.7 * V_C / 3.6)**2 + (3)**2)**(1/2)

# Variables físicas para el agua
v_w = f_w / (np.pi * (d_h/2) ** 2 * 1000 * 60) # Velocidad del agua [m/s]
c_p_w = 4050                        # Calor específico isocórico [J/kgK]
mu_w = 0.0005474                    # Viscosidad dinámica [Pa s]
rho_w = 990                         # Densidad [kg/m^3]
k_w = 0.64                          # Conductividad térmica [W/mK]

m_dot_w = rho_w * f_w / (1000 * 60) # Flujo másico [kg/s]
C_w = m_dot_w * c_p_w               # Heat transfer rate [W/K]

Re_w = Re(rho_w, v_w, d_h, mu_w)    # Número de Reynolds
Pr_w = Pr(mu_w, c_p_w, k_w)         # Número de Prandtl

# Valores para el aire (30°C)
V_car = 100                         # Velocidad del carro [km/h]
v_a = V_a(V_car)                    # Velocidad del aire [m/s]
t_i_a = 30                          # Temperatura de entrada [°C]

A_a = L_rad * H_rad * np.cos(theta) # Área frontal del radiador [m^2]
mu_a = 18.6 * 10**(-6)              # Viscosidad dinámica [Pa s]
c_p_a = 1006                        # Calor específico isobárico [J/kgK]
P_a = 101.35                        # Presión atmosférica a nivel del mar [kPa]
R_a = 0.287                         # Constante de gas para el aire [kJ/kgK]
rho_a = P_a / (R_a * (t_i_a + 273)) # Densidad del aire [kg / m^3]
k_a = 0.025                         # Conductividad térmica [W/mK]

m_dot_a = rho_a * A_a * v_a         # Flujo másico del aire [kg /s]
C_a = m_dot_a * c_p_a               # Heat transfer rate [W/K]

Re_a = Re(rho_a, v_a, d_h, mu_a)    # Número de Reynolds
Pr_a = Pr(mu_a, c_p_a, k_a)         # Número de Prandtl
Nu_A = Nu_a(Re_a, Pr_a)             # Nusselt

# Cálculos para el Overall Heat Transfer Coefficient
C_min = min(C_w, C_a)
C_max = max(C_w, C_a)
C_r = C_min / C_max

h_a = k_a * Nu_A / d_h
UA = (eta_0 * h_a * A_0)
U = UA / A_0

NTU = UA / C_min

# Cálculo de la eficiencia y calor disipado al atravesar el primer radiador
epsilon = 1 - np.exp((NTU**0.22 / C_r) * (np.exp(-C_r * NTU**0.78) - 1))
Q_dot_R1 = epsilon * C_min * abs((t_i_w - t_i_a))

# Temperatura del agua y del aire al salir del primer radiador
t_o_w_R1 = t_i_w - Q_dot_R1 / (C_w)
t_o_a_R1 = t_i_a + Q_dot_R1 / (C_a)

# Cálculo de la eficiencia y calor disipado al atravesar el segundo radiador
Q_dot_R2 = epsilon * C_min * abs((t_o_w_R1 - t_i_a))

# Temperatura del agua y del aire al salir del segundo radiador
t_o_w_R2 = t_o_w_R1 - Q_dot_R2 / (C_w)
t_o_a_R2 = t_i_a + Q_dot_R2 / (C_a)

print(f"C min: {C_min:.2f} W/K")
print(f"C max: {C_max:.2f} W/K")
print(f"Eficiencia: {epsilon:.2f}")
print(f"NTU: {NTU:.2f} ")
print(f"U: {U:.2f} W/(m^2 °C)")
print(f"Velocidad aire:  {v_a:.2f} m/s")
print(f"Water Temp In: {t_i_w:.2f} °C")
print(f"Water Temp Out: {t_o_w_R2:.2f} °C")

"""**Gráficas de resultados del enfriamiento para un caudal fijo. Temperatura de entrada y velocidad del carro varían**"""

# Parámetros que se pueden modificar: velocidades del carro y temperaturas de entrada
Vcar_vec  = np.linspace(0.0, 100.0, 241)     # [km/h]
Tin_list  = [35, 45, 50, 55]                 # [°C]
Tin_vec   = np.linspace(min(Tin_list), max(Tin_list), 121)
TAU_LIST    = [130, 150, 170]       # [Nm] torques representativos (par bajo / medio / alto)

# Lado aire (vectorizado en velocidad)
v_a     = V_a(Vcar_vec)                      # [m/s]
m_dot_a = rho_a * A_a * v_a                  # [kg/s]
C_a     = m_dot_a * c_p_a                    # [W/K]
Re_a    = Re(rho_a, v_a, d_h, mu_a)
Nu_A    = Nu_a(Re_a, Pr_a)
h_a     = k_a * Nu_A / d_h                   # [W/m^2K]
UA      = eta_0 * h_a * A_0                  # [W/K]

# Lado agua (constante por caudal fijo)
m_dot_w = rho_w * f_w / (1000 * 60)          # [kg/s]
C_w     = m_dot_w * c_p_w                    # [W/K]

# Relaciones de capacidad y NTU (vs velocidad)
C_min = np.minimum(C_w, C_a)
C_max = np.maximum(C_w, C_a)
C_r   = np.clip(C_min / np.clip(C_max, 1e-12, None), 1e-12, None)
NTU   = np.clip(UA / np.clip(C_min, 1e-12, None), 1e-12, None)
eps   = 1 - np.exp((NTU**0.22 / C_r) * (np.exp(-C_r * NTU**0.78) - 1))

# Elaborar gráficas
fig, (axT2d, axQ2d) = plt.subplots(1, 2, figsize=(13, 5), sharex=True)

for Tin in Tin_list:
  # Radiador 1
  Q_dot_R1 = eps * C_min * abs(Tin - t_i_a)           # [W]
  T_out_R1 = Tin - Q_dot_R1 / np.clip(C_w, 1e-12, None)  # [°C]

  # Radiador 2
  Q_dot_R2 = eps * C_min * abs(T_out_R1 - t_i_a)           # [W]
  T_out_R2 = T_out_R1 - Q_dot_R2 / np.clip(C_w, 1e-12, None)  # [°C]

  Q_dot_Net = Q_dot_R1 + Q_dot_R2

  line, = axT2d.plot(Vcar_vec, T_out_R2, label=f"T_in={Tin}°C")
  axQ2d.plot(Vcar_vec, Q_dot_Net, label=f"T_in={Tin}°C")

  # Referencia de T_in
  axT2d.axhline(Tin, ls="--", lw=1.0, color=line.get_color(), alpha=0.3, zorder=0)

# Graficar setpoint
axT2d.axhline(T_set, ls="--", lw=1.4, color="k", alpha=0.65)

# Graficar curvas de Cooling Load para torques específicos
Omega_rpm = Vcar_vec * RPM_PER_KMH
demand_handles = []
for tau in TAU_LIST:
    eta_m_vec = eficiencia(Omega_rpm, tau)  # vector vs velocidad
    CL_vec = fs * tau * (Omega_rpm * 2*np.pi/60) / np.clip(eta_m_vec, 1e-6, None) * (1/eta_c - eta_m_vec)  # [W]
    h, = axQ2d.plot(Vcar_vec, CL_vec, '--', color='k', linewidth=1.4, alpha=0.75, label=f"CL τ={tau} Nm")
    demand_handles.append(h)

# Títulos y leyendas de las gráficas
axT2d.set_title(f"Outlet Temperature vs Vehicle Speed (Fixed Flow Rate = {f_w} L/min)")
axT2d.set_xlabel("Vehicle Speed [km/h]")
axT2d.set_ylabel("Outlet Temperature [°C]")
axT2d.grid(True, alpha=0.3)
axT2d.legend(title="Curves by Inlet Temperature", loc="best")

axQ2d.set_title(f"Cooling Potential vs Vehicle Speed (Fixed Flow Rate = {f_w} L/min)")
axQ2d.set_xlabel("Vehicle Speed [km/h]")
axQ2d.set_ylabel("Cooling Potential [W]")
axQ2d.grid(True, alpha=0.3)
axQ2d.legend(title="Curves by Inlet Temperature", loc="best")

plt.tight_layout()
plt.show()

# Mallado 2D: V × Tin
V_m, Tin_m = np.meshgrid(Vcar_vec, Tin_vec)

# Recalcular aire en malla V_m
v_a_m     = V_a(V_m)
m_dot_a_m = rho_a * A_a * v_a_m
C_a_m     = m_dot_a_m * c_p_a
Re_a_m    = Re(rho_a, v_a_m, d_h, mu_a)
Nu_A_m    = Nu_a(Re_a_m, Pr_a)
h_a_m     = k_a * Nu_A_m / d_h
UA_m      = eta_0 * h_a_m * A_0

# Agua (constante, broadcast a malla)
C_w_m = np.full_like(V_m, C_w)

# Relaciones en malla
C_min_m = np.minimum(C_w_m, C_a_m)
C_max_m = np.maximum(C_w_m, C_a_m)
C_r_m   = np.clip(C_min_m / np.clip(C_max_m, 1e-12, None), 1e-12, None)
NTU_m   = np.clip(UA_m    / np.clip(C_min_m, 1e-12, None), 1e-12, None)
eps_m   = 1 - np.exp((NTU_m**0.22 / C_r_m) * (np.exp(-C_r_m * NTU_m**0.78) - 1))

# Campos en malla; Radiador 1
Q_dot_m_R1 = eps_m * C_min_m * np.abs(Tin_m - t_i_a)             # [W]
T_out_m_R1 = Tin_m - Q_dot_m_R1 / np.clip(C_w_m, 1e-12, None)    # [°C]

# Radiador 2
Q_dot_m_R2 = eps_m * C_min_m * np.abs(T_out_m_R1 - t_i_a)             # [W]
T_out_m_R2 = T_out_m_R1 - Q_dot_m_R2 / np.clip(C_w_m, 1e-12, None)    # [°C]

Q_dot_m_Net = Q_dot_m_R1 + Q_dot_m_R2

# Titulo y leyendas de Superficie 3D: T_out(V, Tin)
fig = plt.figure(figsize=(12, 5))
ax = fig.add_subplot(121, projection='3d')
surf = ax.plot_surface(V_m, Tin_m, T_out_m_R2, cmap='viridis', edgecolor='none')
ax.set_xlabel('Vehicle Speed [km/h]')
ax.set_ylabel('Inlet Temperature [°C]')
ax.set_zlabel('Outlet Temperature [°C]')
ax.set_title(f"Outlet Temperature Surface T_out(V, T_in)\n(Fixed Flow Rate = {f_w} L/min)")
fig.colorbar(surf, ax=ax, shrink=0.6, aspect=12, pad=0.08, label='Outlet Temperature [°C]')
ax.view_init(elev=25, azim=235)

# Titulo y leyendas de Superficie 3D: Q̇(V, T_in)
ax2 = fig.add_subplot(122, projection='3d')
surf2 = ax2.plot_surface(V_m, Tin_m, Q_dot_m_Net/1000.0, cmap='plasma', edgecolor='none')  # [kW]
ax2.set_xlabel('Vehicle Speed [km/h]')
ax2.set_ylabel('Inlet Temperature [°C]')
ax2.set_zlabel('Cooling Potential [kW]')
ax2.set_title(f"Cooling Potential Q̇(V, T_in)\n(Fixed Flow Rate = {f_w} L/min)")
fig.colorbar(surf2, ax=ax2, shrink=0.6, aspect=12, pad=0.08, label='Cooling Potential [kW]')
ax2.view_init(elev=25, azim=235)

plt.tight_layout()
plt.show()

"""**Superficies 3D de balance térmico**"""

# Parámetros que se pueden modificar: rango de velocidades, torques y temperaturas de entrada
Vcar_vec   = np.linspace(0.0, 100.0, 161)      # [km/h]
Tau_vec    = np.linspace(0.0, 200.0, 161)     # [Nm]
Tin_panels = [35, 45, 55]                     # [°C]

# Crear mallas
V_m, Tau_m = np.meshgrid(Vcar_vec, Tau_vec)   # (τ, V) en malla para compatibilidad con eficiencia(Ω, τ)

# Cálculos para el aire
v_a_m     = V_a(V_m)                               # [m/s]
m_dot_a_m = rho_a * A_a * v_a_m                    # [kg/s]
C_a_m     = m_dot_a_m * c_p_a                      # [W/K]
Re_a_m    = Re(rho_a, v_a_m, d_h, mu_a)
Nu_A_m    = Nu_a(Re_a_m, Pr_a)
h_a_m     = k_a * Nu_A_m / d_h                     # [W/m^2K]
UA_m      = eta_0 * h_a_m * A_0                    # [W/K]

# Cálculos para el agua
m_dot_w = rho_w * f_w / (1000 * 60)                # [kg/s]
C_w     = m_dot_w * c_p_w                          # [W/K]
C_w_m   = np.full_like(V_m, C_w)

# Cálculos para el NTU
C_min_m = np.minimum(C_w_m, C_a_m)
C_max_m = np.maximum(C_w_m, C_a_m)
C_r_m   = np.clip(C_min_m / np.clip(C_max_m, 1e-12, None), 1e-12, None)
NTU_m   = np.clip(UA_m    / np.clip(C_min_m, 1e-12, None), 1e-12, None)
eps_m   = 1 - np.exp((NTU_m**0.22 / C_r_m) * (np.exp(-C_r_m * NTU_m**0.78) - 1))

# Cálculo el cooling Load
Omega_rpm_m = V_m * RPM_PER_KMH
eta_m_m     = np.clip(eficiencia(Omega_rpm_m, Tau_m), 1e-6, None)
CL_m        = fs * Tau_m * (Omega_rpm_m * 2*np.pi/60) / eta_m_m * (1/eta_c - eta_m_m)  # [W]

# Figura con paneles por Tin
fig = plt.figure(figsize=(6 * len(Tin_panels), 5))

for i, Tin in enumerate(Tin_panels, start=1):
    # Cooling Potential disponible de los radiadores para este Tin
    CP_m_R1 = eps_m * C_min_m * np.abs(Tin - t_i_a)   # [W]
    T_out_m_R1 = Tin - CP_m_R1 / np.clip(C_w_m, 1e-12, None)  # [°C]

    CP_m_R2 = eps_m * C_min_m * np.abs(T_out_m_R1 - t_i_a)   # [W]
    T_out_m_R2 = T_out_m_R1 - CP_m_R2 / np.clip(C_w_m, 1e-12, None)  # [°C]

    CP_m_Net = CP_m_R1 + CP_m_R2

    # Balance térmico = CL - CP
    BAL_m   = CL_m - CP_m_Net                         # [W]
    BAL_kW  = BAL_m / 1000.0                          # [kW]

    # Graficar por colores: Rojo si CL es mayor; Azul si CP es mayor
    z_abs = float(np.nanmax(np.abs(BAL_kW))) if np.isfinite(np.nanmax(np.abs(BAL_kW))) else 1.0
    if z_abs == 0: z_abs = 1.0
    norm = TwoSlopeNorm(vmin=-z_abs, vcenter=0.0, vmax=z_abs)
    cmap = plt.cm.coolwarm

    ax = fig.add_subplot(1, len(Tin_panels), i, projection='3d')
    colors = cmap(norm(BAL_kW))
    surf = ax.plot_surface(V_m, Tau_m, BAL_kW,
                           facecolors=colors, linewidth=0, antialiased=False, shade=False)

    # Títulos y leyendas
    ax.set_title(f"Thermal Balance = Cooling Load - Cooling Potential\nT_in = {Tin} °C  (Flow Rate = {f_w} L/min)")
    ax.set_xlabel("Vehicle Speed [km/h]")
    ax.set_ylabel("Torque [Nm]")
    ax.set_zlabel("Thermal Balance [kW]")
    ax.set_zlim(-z_abs, z_abs)
    ax.view_init(elev=25, azim=230)
    ax.xaxis.pane.set_alpha(0.05); ax.yaxis.pane.set_alpha(0.05); ax.zaxis.pane.set_alpha(0.05)

plt.tight_layout()
plt.show()

"""**Simulación temperatura del agua para ciclos M→C→RA→RB**"""

# Parámetros que se pueden modificar: Temperaturas de entrada; Torque y RPM del motor
Tin_list     = [35, 40, 45, 50, 55]            # [°C] curvas
rpm_sel, tau_sel = (4500, 150)                 # Par (rpm, Nm) del motor
n_cycles     = 15                              # número de ciclos (M,C,R)

# Pre-cálculos del agua que no cambian porque el caudal es fijo
m_dot_w = rho_w * f_w / (1000 * 60)        # [kg/s]
C_w     = m_dot_w * c_p_w                  # [W/K]

# Funciones auxiliares
def radiator_eps_at_speed(V_kmh):
    # Devuelve (eps, C_min, C_a, UA) para la velocidad vehicular dada [km/h]
    v_a = V_a(V_kmh)                                 # m/s
    m_dot_a = rho_a * A_a * v_a                      # kg/s
    C_a = m_dot_a * c_p_a                            # W/K
    Re_a = Re(rho_a, v_a, d_h, mu_a)
    Nu_A = Nu_a(Re_a, Pr_a)
    h_a  = k_a * Nu_A / d_h                          # W/m^2K
    UA   = eta_0 * h_a * A_0                         # W/K
    C_min = min(C_w, C_a)
    C_max = max(C_w, C_a)
    C_r   = max(C_min / C_max, 1e-12)
    NTU   = max(UA / max(C_min, 1e-12), 1e-12)
    eps   = 1 - np.exp((NTU**0.22 / C_r) * (np.exp(-C_r * NTU**0.78) - 1))
    return eps, C_min, C_a, UA

def stage_heats(rpm, tau):
    # Devuelve (Q_motor, Q_ctrl, V_kmh, eps)
    V_kmh = rpm / RPM_PER_KMH
    eta_m = np.clip(eficiencia(rpm, tau), 1e-6, 0.999)
    omega = rpm * 2*np.pi/60.0                       # rad/s
    P_mech = tau * omega                             # W

    # Cooling Load
    Q_motor = fs * P_mech * (1/eta_m - 1)
    Q_ctrl  = fs * (P_mech/eta_m) * (1/eta_c - 1)
    eps, _, _, _ = radiator_eps_at_speed(V_kmh)
    return Q_motor, Q_ctrl, V_kmh, eps

def run_cycle_trace(T0, rpm, tau, order=("M","C","R")):
    # Devuelve arrays (x_labels, T_trace) aplicando 'order' repetida n_cycles veces desde T0
    Qm, Qc, V_kmh, eps = stage_heats(rpm, tau)

    # Necesitamos C_min para este V (para el radiador)
    eps_tmp, C_min_tmp, _, _ = radiator_eps_at_speed(V_kmh)

    x_labels = ["Start"]
    T = T0
    T_list = [T0]

    for cyc in range(n_cycles):
        for s in order:
            if s == "M": # Motor
                T = T + Qm / C_w
                x_labels.append(f"M{cyc+1}")

            elif s == "C": # Controlador
                T = T + Qc / C_w
                x_labels.append(f"C{cyc+1}")

            elif s in ("RA", "RB"): # Radiador
                dT = T - t_i_a
                Qrad = eps_tmp * C_min_tmp * abs(dT)
                T = T - np.sign(dT) * Qrad / C_w
                x_labels.append(s+f"{cyc+1}")

            T_list.append(T)

    return x_labels, np.array(T_list)

# Gráfica única (Orden M→C→RA→RB)
fig, ax = plt.subplots(figsize=(9, 5))

for Tin in Tin_list:
    labels, Ttrace = run_cycle_trace(Tin, rpm_sel, tau_sel, order=("M","C","RA","RB"))
    x = np.arange(len(labels))
    line, = ax.plot(x, Ttrace, marker='o', label=f"T_in={Tin}°C")

    # Referencia horizontal a Tin
    ax.axhline(Tin, ls='--', lw=0.9, color=line.get_color(), alpha=0.35, zorder=0)

# Títulos y leyendas de la gráfica
ax.set_title(f"Cooling cycles — Path: M→C→R→R  |  {rpm_sel} rpm, {tau_sel} Nm\n"
             f"(Water flow rate = {f_w} L/min; V = {rpm_sel/RPM_PER_KMH:.1f} km/h; A = {A_0:.2f} m$^2$; $\\theta$ = {theta*180 / np.pi:.0f}°)")
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=7)
ax.set_ylabel("Water temperature [°C]")
ax.set_xlabel("Loop number")
ax.grid(True, alpha=0.3)
ax.legend(title="Curves per T_in", loc="best")

# Benchmark temperatura de agua para el motor
ax.axhline(T_set, ls="--", lw=1.2, color="k", alpha=0.6)

plt.tight_layout()
plt.show()

"""**Cálculos de presión**"""

import numpy as np

# Parámetros conocidos
g = 9.81              # gravedad (m/s²)
Q_lpm = 15.3          # caudal en L/min
Q = Q_lpm / 1000 / 60 # caudal en m³/s

# Definición de tramos con las nuevas longitudes
segmentos = [
    {"nombre": "Bomba→Motor",       "L": 0.62, "D": 0.010, "Ks": [0.5, 0.5]},  # ejemplo: 2 codos
    {"nombre": "Motor→Controlador", "L": 0.25, "D": 0.014, "Ks": [0.5]},       # ejemplo: 1 codo
    {"nombre": "Controlador→Radiador","L": 0.55,"D": 0.014, "Ks": [0.5, 0.5]},  # ejemplo: 2 codos
    {"nombre": "Radiador→Bomba",     "L": 1.00, "D": 0.016, "Ks": [0.5]},       # ejemplo: 1 codo
]

def hf(L, D, Q, f=0.02):
    """Pérdida por fricción (Darcy–Weisbach)"""
    v = Q / (np.pi * (D/2)**2)
    return f * (L/D) * v**2 / (2*g)

def hm(Ks, D, Q):
    """Pérdidas menores (suma de K * v²/2g)"""
    v = Q / (np.pi * (D/2)**2)
    return sum(Ks) * v**2 / (2*g)

# Cálculo de altura manométrica
H_total = 0
print(f"Caudal: {Q_lpm} L/min ({Q:.5f} m³/s)\n")
for seg in segmentos:
    h_f = hf(seg["L"], seg["D"], Q)
    h_m = hm(seg["Ks"], seg["D"], Q)
    H_total += (h_f + h_m)
    print(f"{seg['nombre']}:")
    print(f"  hf = {h_f:.3f} m")
    print(f"  hm = {h_m:.3f} m")
    print(f"  h_seg = {h_f + h_m:.3f} m\n")

print(f"Altura manométrica total: {H_total:.3f} m")

import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d

# Define flow range for Emrax 228
flow = np.linspace(0.1, 30, 300)

# Emrax 228 pressure drop model (logarithmic approximation)
P_emrax = 0.4 * np.log(flow + 1)

# DTI HV550 digitized data (flow vs. pressure)
flow_dti = np.array([
    7.0, 10.0, 11.5, 12.5, 13.0, 14.0, 14.8, 15.0, 15.5, 16.0,
    17.5, 18.5, 19.5, 20.0, 21.0, 22.0, 23.5, 24.0, 24.5, 25.0,
    25.5, 26.0, 26.5, 29.0
])
pressure_dti = np.array([
    0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0,
    1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0,
    2.1, 2.2, 2.3, 2.5
])

# Interpolation: pressure as a function of flow for DTI HV550
pressure_interp_dti = interp1d(flow_dti, pressure_dti, kind='cubic', fill_value='extrapolate')

# Common flow range where both components have data (7–29 L/min)
flow_common = np.linspace(flow_dti.min(), flow_dti.max(), 300)

# Compute individual drops on the common range
P_emrax_common = 0.4 * np.log(flow_common + 1)
P_dti_common = pressure_interp_dti(flow_common)

# Total drop (series)
P_total = P_emrax_common + P_dti_common

# Pump curves
flow_cwa = np.array([0, 10, 20, 30])
pressure_cwa = np.array([1.65, 1.7, 1.65, 1.35])  # bar

flow_ebp = np.array([0, 5, 10, 15, 20, 25, 30])
pressure_ebp = np.array([0.8, 0.77, 0.74, 0.7, 0.63, 0.52, 0.38])  # bar

# Plotting
plt.figure(figsize=(8, 4))

# Component curves
plt.plot(flow, P_emrax, label='Emrax 228 Pressure Drop')
plt.plot(flow_common, P_dti_common, label='DTI HV550 Pressure Drop (interp.)')
plt.plot(flow_common, P_total, label='Combined Emrax + DTI Pressure Drop')

# Pump curves
plt.plot(flow_cwa, pressure_cwa, marker='o', label='CWA150 Pump (13.5 V)')
plt.plot(flow_ebp, pressure_ebp, marker='o', label='EBP40 24 V Pump')

# Labels and legend
plt.xlabel('Flowrate [L/min]')
plt.ylabel('Pressure [bar]')
plt.title('Component Pressure Drops and Pump Curves')
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# pressure_drop_radiator_fan.py
# Requirements: numpy, matplotlib

import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# Inputs (edit these as needed)
# -----------------------------

# Radiator / porous medium
alpha = 1_000_000.0      # face permeability, 1/m^2
t = 0.04                 # thickness, m
C2 = 20.41               # pressure-jump coefficient, 1/m
rho = 1.225              # air density, kg/m^3
mu = 1.81e-5             # dynamic viscosity, Pa·s

# Example velocity to evaluate the porous model (m/s)
v_eval = 10.0

# Fan data: velocity (m/s) vs pressure (Pa)
v_fan = np.array([20.0, 10.0, 0.0])
p_fan = np.array([10.0, 35.0, 60.0])

# ---------------------------------------
# Functions for pressure-drop calculations
# ---------------------------------------

def delta_p_porous(v, alpha, t, C2, rho, mu):
    """
    Δp = ( μ/α * v + C2 * 0.5 * ρ * v^2 ) * t
    v can be scalar or numpy array.
    """
    return (mu/alpha * v + C2 * 0.5 * rho * v**2) * t

def delta_p_quadratic(v, t, C2, rho):
    """
    Quadratic-only model: Δp = C2 * 0.5 * ρ * v^2 * t
    """
    return C2 * 0.5 * rho * v**2 * t

# -----------------------------
# Linear fit for the fan curve
# -----------------------------
# Fit p = m*v + b
m, b = np.polyfit(v_fan, p_fan, 1)

# Goodness of fit (R^2)
p_pred = m * v_fan + b
ss_res = np.sum((p_fan - p_pred)**2)
ss_tot = np.sum((p_fan - np.mean(p_fan))**2)
r2 = 1.0 - ss_res/ss_tot if ss_tot > 0 else np.nan

# -----------------------------
# Example evaluations
# -----------------------------
dp_full = delta_p_porous(v_eval, alpha, t, C2, rho, mu)
dp_quad = delta_p_quadratic(v_eval, t, C2, rho)

print("=== Radiator Δp (air side) ===")
print(f"Inputs: alpha={alpha:.3g}  t={t} m  C2={C2}  rho={rho} kg/m^3  mu={mu} Pa·s")
print(f"Velocity v = {v_eval} m/s")
print(f"Δp (full porous model)     = {dp_full:.3f} Pa")
print(f"Δp (quadratic-only model)  = {dp_quad:.3f} Pa\n")

print("=== Fan linear fit (p = m*v + b) ===")
print(f"Slope m = {m:.4f} Pa/(m/s)")
print(f"Intercept b = {b:.4f} Pa")
print(f"R^2 = {r2:.4f}")

# -----------------------------
# Plot fan data + linear fit
# -----------------------------
v_line = np.linspace(min(v_fan)-1, max(v_fan)+1, 100)
p_line = m * v_line + b

plt.figure()
plt.plot(v_fan, p_fan, "o", label="Fan data")
plt.plot(v_line, p_line, "-", label="Linear fit")

# Put equation on the chart
eq_text = f"p = {m:.2f}·v + {b:.2f}\n$R^2$ = {r2:.3f}"
# place near the top-left of the data range
xpos = v_line.min() + 0.05*(v_line.max() - v_line.min())
ypos = p_line.max() - 0.1*(p_line.max() - p_line.min())
plt.text(xpos, ypos, eq_text)

plt.title("Pressure Drop (Pa) vs Velocity (m/s)")
plt.xlabel("Velocity (m/s)")
plt.ylabel("Pressure (Pa)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()