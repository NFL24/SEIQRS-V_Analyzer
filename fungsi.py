"""
Fungsi untuk model SEIQRS-V
Berisi: Model matematika, metode numerik, dan perhitungan ekuilibrium
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# MODEL MATEMATIKA
def seiqrs_v_model(t, y, params):
    S, E, I, Q, R, V = y
    A, beta, mu, rho, theta, chi, gamma, alpha, delta, eta, epsilon = params
    dS = A - beta * S * I - mu * S - rho * S + theta * R + chi * V
    dE = beta * S * I - mu * E - gamma * E
    dI = gamma * E - mu * I - alpha * I - delta * I - eta * I
    dQ = delta * I - mu * Q - alpha * Q - epsilon * Q
    dR = epsilon * Q - mu * R - theta * R + eta * I
    dV = rho * S - mu * V - chi * V
    return np.array([dS, dE, dI, dQ, dR, dV])

# METODE NUMERIK
def rk4_classical(f, y0, t_span, h, params):
    t = np.arange(t_span[0], t_span[1] + h, h)
    n = len(t)
    y = np.zeros((n, len(y0)))
    y[0] = y0
    for i in range(n - 1):
        k1 = f(t[i], y[i], params)
        k2 = f(t[i] + h/2, y[i] + h/2 * k1, params)
        k3 = f(t[i] + h/2, y[i] + h/2 * k2, params)
        k4 = f(t[i] + h, y[i] + h * k3, params)
        y[i + 1] = y[i] + (h/6) * (k1 + 2*k2 + 2*k3 + k4)
    return t, y

def rk5_butcher(f, y0, t_span, h, params):
    t = np.arange(t_span[0], t_span[1] + h, h)
    n = len(t)
    y = np.zeros((n, len(y0)))
    y[0] = y0
    for i in range(n - 1):
        k1 = f(t[i], y[i], params)
        k2 = f(t[i] + h/4, y[i] + h/4 * k1, params)
        k3 = f(t[i] + h/4, y[i] + h/8 * k1 + h/8 * k2, params)
        k4 = f(t[i] + h/2, y[i] - h/2 * k2 + h * k3, params)
        k5 = f(t[i] + 3*h/4, y[i] + 3*h/16 * k1 + 9*h/16 * k4, params)
        k6 = f(t[i] + h, y[i] - 3*h/7 * k1 + 2*h/7 * k2 + 12*h/7 * k3 - 12*h/7 * k4 + 8*h/7 * k5, params)
        y[i + 1] = y[i] + (h/90) * (7*k1 + 32*k3 + 12*k4 + 32*k5 + 7*k6)
    return t, y

# REPRODUCTION NUMBER
def hitung_r0(params):
    """Menghitung Basic Reproduction Number (R0)"""
    beta, gamma, mu, alpha, delta, eta = params[1], params[6], params[2], params[7], params[8], params[9]
    denom = (mu + gamma) * (mu + alpha + delta + eta)
    return (beta * gamma) / denom if denom != 0 else 0

# TITIK EKUILIBRIUM
def hitung_titik_ekuilibrium_bebas_virus(params, N=100):
    """Titik Ekuilibrium Bebas Virus (Persamaan 7)"""
    return {
        'S': N, 'E': 0.0, 'I': 0.0,
        'Q': 0.0, 'R': 0.0, 'V': 0.0,
        'Total': N
    }

def hitung_titik_ekuilibrium_endemik(params):
    """Titik Ekuilibrium Endemik (Persamaan 8)"""
    A, beta, mu, rho, theta, chi, gamma, alpha, delta, eta, epsilon = params
    
    R0 = hitung_r0(params)
    if R0 <= 1:
        return None
    
    S_star = 1.0 / R0 if R0 != 0 else 0
    
    numerator = (mu + theta) * (mu + alpha + epsilon) * (mu + rho) + rho * chi * mu - A * R0 * (mu + chi)
    denominator = (mu + chi) * R0 * (theta * epsilon * delta + (mu + alpha + epsilon) * R0 * theta * eta - beta * mu - beta * theta)
    
    I_star = numerator / denominator if denominator != 0 else 0
    E_star = ((mu + alpha + delta + eta) / gamma) * I_star if gamma != 0 else 0
    Q_star = (delta / (mu + alpha + epsilon)) * I_star if (mu + alpha + epsilon) != 0 else 0
    R_star = ((epsilon * delta + eta * (mu + alpha + epsilon)) / ((mu + theta) * (mu + alpha + epsilon))) * I_star \
             if ((mu + theta) * (mu + alpha + epsilon)) != 0 else 0
    V_star = (rho / (mu + chi)) * (1.0 / R0) if (mu + chi != 0 and R0 != 0) else 0
    
    total = S_star + E_star + I_star + Q_star + R_star + V_star
    
    return {
        'S': S_star, 'E': E_star, 'I': I_star,
        'Q': Q_star, 'R': R_star, 'V': V_star,
        'Total': total
    }

# FUNGSI GRAFIK
def style_plot(fig, ax):
    """Styling untuk plot dengan high contrast"""
    fig.patch.set_facecolor('#161b22')
    ax.set_facecolor('#0d1117')
    
    ax.tick_params(axis='x', colors='white', labelsize=10)
    ax.tick_params(axis='y', colors='white', labelsize=10)
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.title.set_color('white')
    ax.title.set_weight('bold')
    
    ax.grid(True, alpha=0.2, color='white', linestyle='--')
    for spine in ax.spines.values():
        spine.set_edgecolor('white')
    return fig

def get_comparison_plot(t4, y4, t5, y5):
    labels = ['Susceptible', 'Exposed', 'Infectious', 'Quarantined', 'Recovered', 'Vaccinated']
    fig, axs = plt.subplots(2, 3, figsize=(14, 10))
    axs = axs.flatten()
    
    for i in range(6):
        axs[i].plot(t4, y4[:, i], color='#58a6ff', linewidth=4, label='RK4', alpha=0.6)
        axs[i].plot(t5, y5[:, i], color='#ff7b72', linewidth=2, linestyle='--', label='RK5')
        axs[i].set_title(labels[i])
        axs[i].set_xlabel("Waktu (Hari)")
        axs[i].set_ylabel("Jumlah Komputer")
        axs[i].legend(facecolor='#161b22', labelcolor='white')
        style_plot(fig, axs[i])
        
    plt.tight_layout()
    return fig

def get_error_plot(t, y4, y5):
    diff = np.abs(y4 - y5)
    labels = ['S', 'E', 'I', 'Q', 'R', 'V']
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for i in range(6):
        ax.plot(t, diff[:, i], label=labels[i], linewidth=2)
        
    ax.set_yscale('log')
    ax.set_title("Selisih Absolut (Error) - Skala Log")
    ax.set_xlabel("Waktu (Hari)")
    ax.set_ylabel("Nilai Error")
    ax.legend(facecolor='#161b22', labelcolor='white')
    style_plot(fig, ax)
    return fig

def get_3d_trajectory_plot(y):
    """Grafik 3D Trajectory untuk S, E, I"""
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    S, E, I = y[:, 0], y[:, 1], y[:, 2]
    
    # Plot trajectory
    ax.plot(S, E, I, color='#58a6ff', linewidth=2, alpha=0.7)
    
    # Titik awal dan akhir
    ax.scatter([S[0]], [E[0]], [I[0]], color='#7ee787', s=100, label='Start', marker='o')
    ax.scatter([S[-1]], [E[-1]], [I[-1]], color='#ff7b72', s=100, label='End', marker='s')
    
    ax.set_xlabel('Susceptible (S)', color='white')
    ax.set_ylabel('Exposed (E)', color='white')
    ax.set_zlabel('Infectious (I)', color='white')
    ax.set_title('3D Phase Portrait: S-E-I', color='white', fontweight='bold')
    
    fig.patch.set_facecolor('#161b22')
    ax.set_facecolor('#0d1117')
    ax.tick_params(colors='white')
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False
    ax.grid(True, alpha=0.2, color='white')
    ax.legend(facecolor='#161b22', labelcolor='white')
    
    return fig

def get_sensitivity_plot(param_name, param_values, all_results):
    """Plot untuk analisis sensitivitas parameter"""
    fig, axs = plt.subplots(2, 3, figsize=(15, 10))
    axs = axs.flatten()
    labels = ['Susceptible', 'Exposed', 'Infectious', 'Quarantined', 'Recovered', 'Vaccinated']
    colors = ['#58a6ff', '#7ee787', '#ff7b72', '#ffa657', '#d2a8ff', '#f778ba']
    
    for i in range(6):
        for idx, (val, result) in enumerate(zip(param_values, all_results)):
            t, y = result
            axs[i].plot(t, y[:, i], color=colors[idx % len(colors)], 
                       linewidth=2, label=f'{param_name}={val:.3f}', alpha=0.7)
        
        axs[i].set_title(labels[i])
        axs[i].set_xlabel("Waktu (Hari)")
        axs[i].set_ylabel("Jumlah")
        axs[i].legend(facecolor='#161b22', labelcolor='white', fontsize=8)
        style_plot(fig, axs[i])
    
    plt.suptitle(f'Analisis Sensitivitas Parameter {param_name}', 
                 color='white', fontsize=16, fontweight='bold', y=0.995)
    plt.tight_layout()
    return fig