#!/usr/bin/env python3
"""
Snoopuron v7.1 — Reference Modular Python Implementations of All 9 Math Lab Neural Models.
Used for cross-language numerical parity, analytical benchmarking, and standalone research scripts.
"""

from math import erfc, pi, sqrt
import numpy as np


def simulate_rc_membrane(K_o=4.0, alpha=0.04, R_in_MOhm=150.0, C_m_pF=150.0, I_inj_pA=100.0):
    K_i, Na_o, Na_i = 140.0, 145.0, 12.0
    E_K = 61.5 * np.log10(K_o / K_i)
    V_rest = 61.5 * np.log10((K_o + alpha * Na_o) / (K_i + alpha * Na_i))
    tau_ms = (R_in_MOhm * C_m_pF) / 1000.0
    dV_ss = (R_in_MOhm * I_inj_pA) / 1000.0
    t = np.arange(0.0, 182.0, 2.0)
    V = np.full_like(t, V_rest, dtype=float)
    on = (t >= 20.0) & (t <= 120.0)
    V[on] = V_rest + dV_ss * (1.0 - np.exp(-(t[on] - 20.0) / max(0.5, tau_ms)))
    V_peak = V_rest + dV_ss * (1.0 - np.exp(-100.0 / max(0.5, tau_ms)))
    off = t > 120.0
    V[off] = V_rest + (V_peak - V_rest) * np.exp(-(t[off] - 120.0) / max(0.5, tau_ms))
    return {"E_K": E_K, "V_rest": V_rest, "tau_ms": tau_ms, "t": t, "V": V}


def simulate_hh4(I1=12.0, gNa_pct=100.0, gK_pct=100.0, dt2_ms=0.0, method="euler", dt=0.025):
    gNa, gK, gL = 120.0 * (gNa_pct / 100.0), 36.0 * (gK_pct / 100.0), 0.3
    ENa, EK, EL, Cm = 50.0, -77.0, -54.387, 1.0

    def rates(V):
        u = V + 65.0
        am = 1.0 if abs(25.0 - u) < 1e-4 else (0.1 * (25.0 - u)) / (np.exp((25.0 - u) / 10.0) - 1.0)
        bm = 4.0 * np.exp(-u / 18.0)
        ah = 0.07 * np.exp(-u / 20.0)
        bh = 1.0 / (np.exp((30.0 - u) / 10.0) + 1.0)
        an = 0.1 if abs(10.0 - u) < 1e-4 else (0.01 * (10.0 - u)) / (np.exp((10.0 - u) / 10.0) - 1.0)
        bn = 0.125 * np.exp(-u / 80.0)
        return am, bm, ah, bh, an, bn

    def rhs(tk, y):
        V, m, h, n = y
        am, bm, ah, bh, an, bn = rates(V)
        ist = I1 if (3.0 <= tk <= 4.5) else 0.0
        if dt2_ms > 0 and (3.0 + dt2_ms <= tk <= 4.5 + dt2_ms):
            ist += I1
        i_ion = gNa * (m ** 3) * h * (V - ENa) + gK * (n ** 4) * (V - EK) + gL * (V - EL)
        return np.array([(ist - i_ion) / Cm, am * (1 - m) - bm * m, ah * (1 - h) - bh * h, an * (1 - n) - bn * n])

    am0, bm0, ah0, bh0, an0, bn0 = rates(-65.0)
    steps = int(round(28.0 / dt))
    t = np.arange(steps + 1) * dt
    Y = np.zeros((steps + 1, 4))
    Y[0] = [-65.0, am0 / (am0 + bm0), ah0 / (ah0 + bh0), an0 / (an0 + bn0)]
    for k in range(steps):
        if method == "rk4":
            k1 = rhs(t[k], Y[k])
            k2 = rhs(t[k] + 0.5 * dt, Y[k] + 0.5 * dt * k1)
            k3 = rhs(t[k] + 0.5 * dt, Y[k] + 0.5 * dt * k2)
            k4 = rhs(t[k] + dt, Y[k] + dt * k3)
            Y[k + 1] = Y[k] + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        else:
            Y[k + 1] = Y[k] + dt * rhs(t[k], Y[k])
    return {"t": t, "V": Y[:, 0], "m": Y[:, 1], "h": Y[:, 2], "n": Y[:, 3]}


def simulate_izhikevich_2d(I_ext=10.0, a=0.02, b=0.20, c=-65.0, d=8.0, rebound=False):
    T, dt = 320.0, 0.25
    steps = int(round(T / dt))
    v, u = -65.0, b * (-65.0)
    v_arr, u_arr, spikes = [], [], []
    for k in range(steps + 1):
        tk = k * dt
        if rebound:
            ic = -15.0 if (35.0 <= tk < 115.0) else (I_ext if tk >= 115.0 else 0.0)
        else:
            ic = I_ext if (30.0 <= tk <= 290.0) else 0.0
        v += 0.5 * dt * (0.04 * v * v + 5.0 * v + 140.0 - u + ic)
        v += 0.5 * dt * (0.04 * v * v + 5.0 * v + 140.0 - u + ic)
        u += dt * a * (b * v - u)
        vp = v
        if v >= 30.0:
            vp = 32.0
            spikes.append(tk)
            v = c
            u += d
        v_arr.append(vp)
        u_arr.append(u)
    return {"v": np.array(v_arr), "u": np.array(u_arr), "spikes": spikes}


def simulate_stdp_and_stp(dt_ms=10.0, U=0.45, tau_rec_ms=500.0, freq_Hz=25.0):
    dw = 45.0 * np.exp(-dt_ms / 18.0) if dt_ms > 0 else (-38.0 * np.exp(dt_ms / 22.0) if dt_ms < 0 else 0.0)
    isi = 1000.0 / freq_Hz
    tau_fac = 450.0 if U < 0.25 else 40.0
    x, u = 1.0, U
    epscs = []
    for k in range(10):
        if k > 0:
            x = 1.0 - (1.0 - x) * np.exp(-isi / tau_rec_ms)
            u = U + (u - U) * np.exp(-isi / tau_fac)
            u = u + U * (1.0 - u)
        epscs.append(u * x)
        x *= (1.0 - u)
    norm = 100.0 * np.array(epscs) / epscs[0]
    return {"dw_pct": dw, "norm_epscs": norm, "ppr": float(norm[1] / 100.0)}


def simulate_ddm(mu=1.2, B=1.0, sigma=1.1, n_trials=200, seed=42):
    dt, steps = 0.01, 120
    p_analytic = 1.0 / (1.0 + np.exp((-2.0 * mu * B) / max(0.05, sigma * sigma)))
    rng = np.random.default_rng(seed)
    wins = 0
    for _ in range(n_trials):
        x = 0.0
        decided = False
        for _ in range(steps):
            x += mu * dt + sigma * sqrt(dt) * rng.standard_normal()
            if x >= B:
                wins += 1; decided = True; break
            if x <= -B:
                decided = True; break
        if not decided and x >= 0:
            wins += 1
    return {"p_analytic": float(p_analytic), "p_empirical": wins / n_trials}


def simulate_td_rl(target_trial=45, alpha=0.25, gamma=0.97, R_mag=1.0, omit_probe=False):
    T_steps, t_CS, t_US = 28, 6, 22
    V = np.zeros(T_steps + 2)
    delta_trace = np.zeros(T_steps)
    n_train = max(1, target_trial - 1) if omit_probe else target_trial
    for _ in range(n_train):
        d_cur = np.zeros(T_steps)
        for t in range(T_steps):
            r = R_mag if t == t_US else 0.0
            vn = V[t] if (t_CS <= t <= t_US) else 0.0
            vx = V[t + 1] if (t_CS <= t + 1 <= t_US) else 0.0
            d = r + gamma * vx - vn
            d_cur[t] = d
            if t_CS <= t <= t_US:
                V[t] += alpha * d
        delta_trace = d_cur
    if omit_probe:
        delta_trace = np.array([
            gamma * (V[t + 1] if (t_CS <= t + 1 <= t_US) else 0.0) - (V[t] if (t_CS <= t <= t_US) else 0.0)
            for t in range(T_steps)
        ])
    return {"V": V, "delta": delta_trace}


def simulate_ring_attractor(J1=2.8, J0_neg=1.6, cue_deg=180.0, sigma=0.05, seed=42):
    N = 64
    J0 = -J0_neg
    rad = np.deg2rad(np.arange(N) * (360.0 / N))
    cue_rad = np.deg2rad(cue_deg)
    rng = np.random.default_rng(seed)
    r = np.zeros(N)
    for step in range(501):
        t = step * 2.0
        rec = (J0 * r.mean() + J1 * (np.cos(rad) * np.mean(r * np.cos(rad)) + np.sin(rad) * np.mean(r * np.sin(rad)))) * 0.22
        ext = np.full(N, 0.35)
        if 30.0 <= t <= 200.0:
            ext += 2.6 * np.exp(2.2 * (np.cos(rad - cue_rad) - 1.0))
        x = rec + ext + sigma * rng.standard_normal(N)
        target = np.where(x <= 0.0, 0.0, 45.0 * np.tanh(x / 4.5))
        r = np.maximum(0.0, r + (2.0 / 20.0) * (-r + target))
    dec = (np.rad2deg(np.arctan2(np.sum(r * np.sin(rad)), np.sum(r * np.cos(rad)))) + 360.0) % 360.0
    return {"r": r, "decoded_deg": float(dec), "peak_hz": float(r.max())}


def analyze_wilson_cowan_eia(g=2.4, w_EE=6.5, tau_I=8.0, beta=0.2, I_ext=2.2):
    tau_E, tau_a = 10.0, 220.0
    w_EI, w_IE, w_II = g * 2.4, 6.2, 1.2
    sig = lambda x: 1.0 / (1.0 + np.exp(-(x - 2.2) * 1.35))
    dsig = lambda x: 1.35 * sig(x) * (1.0 - sig(x))

    rE, rI = 0.25, 0.20
    for _ in range(5000):
        fE = -rE + sig((w_EE - beta) * rE - w_EI * rI + I_ext)
        fI = -rI + sig(w_IE * rE - w_II * rI + 0.4)
        if abs(fE) + abs(fI) < 1e-12:
            break
        rE += 0.015 * fE
        rI += 0.015 * fI

    sE = dsig((w_EE - beta) * rE - w_EI * rI + I_ext)
    sI = dsig(w_IE * rE - w_II * rI + 0.4)
    J_full = 1000.0 * np.array([
        [(-1.0 + w_EE * sE) / tau_E, (-w_EI * sE) / tau_E, (-sE) / tau_E],
        [(w_IE * sI) / tau_I,        (-1.0 - w_II * sI) / tau_I, 0.0],
        [beta / tau_a,               0.0,                 -1.0 / tau_a],
    ])
    return {
        "eq": (rE, rI, beta * rE),
        "J_fast_2d": J_full[:2, :2],
        "J_full_3d": J_full,
        "eig_2d": np.linalg.eigvals(J_full[:2, :2]),
        "eig_3d": np.linalg.eigvals(J_full),
    }


def compute_campbell_meanfield(K=400.0, q_nS=0.50, r_Hz=5.0, tau_s_ms=5.0):
    tau_s = tau_s_ms * 1e-3
    mean_G = K * r_Hz * q_nS * tau_s
    var_G = 0.5 * K * r_Hz * (q_nS ** 2) * tau_s
    gL, gInh = 10.0, 8.0
    gTot = gL + mean_G + gInh
    tau_eff = 0.200 / gTot
    mu_V = (gL * (-65.0) + gInh * (-75.0)) / gTot
    sigma_V = max(0.4, (sqrt(var_G) * max(5.0, -mu_V)) / gTot * 1.8)
    r_out = (1.0 / (2.0 * max(0.002, tau_eff))) * erfc((-50.0 - mu_V) / (sqrt(2.0) * sigma_V))
    return {"mean_G": mean_G, "var_G": var_G, "mu_V": mu_V, "sigma_V": sigma_V, "r_out": r_out}
