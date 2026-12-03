import numpy as np
import scipy.integrate as integrate
import matplotlib.pyplot as plt

# --- Параметри ---
a, b = 0.0, 1.0
T = 3.0
theta = 0.5
N = 50
N_T = 100
h = (b - a) / N
dt = T / N_T

x_nodes = np.linspace(a, b, N + 1)
t_nodes = np.linspace(0, T, N_T + 1)

def mu(x):     return 1.0
def beta(x):   return 7.0
def sigma(x):  return 1.0 + x**2

def u0(x):     return 100 * (x - a) * (b - x)
def ua(t):     return 0.0
def ub(t):     return 28 * np.sin(4 * t)
def ub_dt(t):  return 112 * np.cos(4 * t)

def f(x, t):
    return 40 * t * np.exp(-15 * (1 - t)**2) * np.exp(14 * (x - a) * (b - x))

# --- Побудова матриць ---
gauss_pts = np.array([-1/np.sqrt(3), 1/np.sqrt(3)])
gauss_wts = np.array([1.0, 1.0])

M_full = np.zeros((N + 1, N + 1))
A_full = np.zeros((N + 1, N + 1))

for i in range(N):
    x_L = x_nodes[i]
    x_R = x_nodes[i+1]
    M_loc = np.zeros((2, 2))
    A_loc = np.zeros((2, 2))
    for pt, wt in zip(gauss_pts, gauss_wts):
        x_val = x_L + 0.5 * h * (pt + 1)
        detJ = 0.5 * h
        phi = np.array([0.5 * (1 - pt), 0.5 * (1 + pt)])
        dphi_dx = np.array([-1/h, 1/h])
        for row in range(2):
            for col in range(2):
                M_loc[row, col] += wt * detJ * (phi[row] * phi[col])
                A_loc[row, col] += wt * detJ * (
                    mu(x_val) * dphi_dx[col] * dphi_dx[row] +
                    beta(x_val) * dphi_dx[col] * phi[row] +
                    sigma(x_val) * phi[col] * phi[row]
                )
    M_full[i:i+2, i:i+2] += M_loc
    A_full[i:i+2, i:i+2] += A_loc

M = M_full[1:N, 1:N]
A = A_full[1:N, 1:N]

u_full = np.zeros(N + 1)
for i in range(N + 1):
    u_full[i] = u0(x_nodes[i])
q = u_full[1:N]

C_matrix = M + dt * theta * A

E_t = np.zeros(N_T + 1)
D_t = np.zeros(N_T + 1)
P_t = np.zeros(N_T + 1)

def compute_energies(q_current, t_current, step):
    u_curr = np.zeros(N + 1)
    u_curr[1:N] = q_current
    u_curr[0] = ua(t_current)
    u_curr[N] = ub(t_current)
    E_t[step] = 0.5 * u_curr.T @ M_full @ u_curr
    D_t[step] = u_curr.T @ A_full @ u_curr
    F_full = np.zeros(N + 1)
    for i in range(1, N):
        val, _ = integrate.quad(
            lambda x: f(x, t_current) * ( (x - x_nodes[i-1])/h if x < x_nodes[i] else (x_nodes[i+1] - x)/h ),
            x_nodes[i-1], x_nodes[i+1], epsabs=1e-3
        )
        F_full[i] = val
    F_full[0] = integrate.quad(lambda x: f(x, t_current) * (x_nodes[1] - x)/h, x_nodes[0], x_nodes[1], epsabs=1e-3)[0]
    F_full[N] = integrate.quad(lambda x: f(x, t_current) * (x - x_nodes[N-1])/h, x_nodes[N-1], x_nodes[N], epsabs=1e-3)[0]
    P_t[step] = np.dot(F_full, u_curr)

compute_energies(q, 0.0, 0)

for j in range(N_T):
    t_mid = t_nodes[j] + 0.5 * dt
    t_next = t_nodes[j+1]
    
    F_mid = np.zeros(N - 1)
    for i in range(1, N):
        val, _ = integrate.quad(
            lambda x: f(x, t_mid) * ( (x - x_nodes[i-1])/h if x < x_nodes[i] else (x_nodes[i+1] - x)/h ),
            x_nodes[i-1], x_nodes[i+1], epsabs=1e-3
        )
        F_mid[i-1] = val
        
    bc_vector = np.zeros(N - 1)
    bc_vector[-1] += M_full[N-1, N] * ub_dt(t_mid) + A_full[N-1, N] * ub(t_mid)
    
    RHS = F_mid - bc_vector - A @ q
    q_dot = np.linalg.solve(C_matrix, RHS)
    q = q + dt * q_dot
    compute_energies(q, t_next, j + 1)

# --- Побудова графіків ---

# Графік 1: Енергія
plt.figure(figsize=(9, 5))
plt.plot(t_nodes, E_t, color='#1f77b4', linewidth=2.5, label='E(t)')
plt.title('Енергія досліджуваного поля E(t)', fontsize=15, pad=15)
plt.xlabel('Час t', fontsize=12)
plt.ylabel('Енергія', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend(loc='best', fontsize=12)
plt.tight_layout()
plt.show()

# Графік 2: Дисипація
plt.figure(figsize=(9, 5))
plt.plot(t_nodes, D_t, color='#d62728', linewidth=2.5, label='D(t)')
plt.title('Дисипація енергії D(t)', fontsize=15, pad=15)
plt.xlabel('Час t', fontsize=12)
plt.ylabel('Дисипація', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend(loc='best', fontsize=12)
plt.tight_layout()
plt.show()

# Графік 3: Потужність
plt.figure(figsize=(9, 5))
plt.plot(t_nodes, P_t, color='#2ca02c', linewidth=2.5, label='P(t)')
plt.title('Потужність джерел P(t)', fontsize=15, pad=15)
plt.xlabel('Час t', fontsize=12)
plt.ylabel('Потужність', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend(loc='best', fontsize=12)
plt.tight_layout()
plt.show()