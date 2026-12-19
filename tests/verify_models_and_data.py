#!/usr/bin/env python3
"""
Snoopuron v7.1 — Automated Scientific Schema & Numerical Model Verification Suite.
Verifies:
1. All 9 Math Lab computational neuroscience models (analytical limits, RK4 convergence, 2D vs 3D Jacobian).
2. All 10 structured 8-layer Developmental Evidence Records (EV-001..EV-010, primary citations & sample fields).
3. All 16 Global Neuroscience Open Courses & 44 Concept Synthesis Knowledge Cards (explicit epistemic_type enum).
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src", "models"))

import numpy as np
import mathlab_models as mm


def test_content_schemas():
    oc_path = os.path.join(ROOT, "src", "content", "open_courses.json")
    kc_path = os.path.join(ROOT, "src", "content", "knowledge_cards.json")
    ev_path = os.path.join(ROOT, "src", "content", "evidence_ledger.json")

    tracks = json.load(open(oc_path, encoding="utf-8"))
    cards = json.load(open(kc_path, encoding="utf-8"))
    evs = json.load(open(ev_path, encoding="utf-8"))

    courses = [m for tr in tracks for m in tr["modules"]]
    assert len(courses) == 16, f"Expected 16 open courses, got {len(courses)}"
    for c in courses:
        assert c["primaryUrl"].startswith("https://"), f"Invalid URL on {c['id']}"
        assert len(c["linkedCardIds"]) >= 2, f"Course {c['id']} missing Knowledge Card synthesis links"

    valid_enums = {"established_principle", "experimental_methodology", "mechanistic_model", "statistical_normative_theory"}
    assert len(cards) == 44, f"Expected 44 synthesis cards, got {len(cards)}"
    for kc in cards:
        assert kc.get("epistemic_type") in valid_enums, f"Card {kc['id']} missing strict epistemic_type enum"

    assert len(evs) == 10, f"Expected 10 single-study EV records, got {len(evs)}"
    required_layers = {"study", "experiment", "observation", "sample", "provenance", "interpretation", "modelMapping", "verification"}
    for ev in evs:
        assert required_layers.issubset(ev.keys()), f"{ev['evId']} missing layers"

    # Specific Round-2 Peer-Review factual verification assertions
    ev1 = next(x for x in evs if x["evId"] == "EV-001")
    assert "Nature Communications" in ev1["study"]["journal"]
    assert "Fig. 1b" in ev1["provenance"]["location"]
    assert "N = 1" in ev1["sample"]["animalN"]

    ev3 = next(x for x in evs if x["evId"] == "EV-003")
    assert "38 ± 9 ms" in ev3["observation"]["values"] and "15 ± 5 ms" in ev3["observation"]["values"]
    assert "SD" in ev3["observation"]["errorType"]

    ev8 = next(x for x in evs if x["evId"] == "EV-008")
    assert "dentate gyrus" in ev8["experiment"]["cellType"].lower() or "dentate gyrus" in ev8["interpretation"]["limitations"].lower()


def test_all_9_math_models():
    # 1. RC
    rc = mm.simulate_rc_membrane()
    assert -80.0 < rc["V_rest"] < -65.0 and abs(rc["tau_ms"] - 22.5) < 1e-9

    # 2. HH4 Euler vs RK4 convergence
    hh_eu = mm.simulate_hh4(method="euler", dt=0.025)
    hh_rk = mm.simulate_hh4(method="rk4", dt=0.005)
    assert abs(hh_eu["V"].max() - hh_rk["V"].max()) < 0.8, "HH4 Euler vs RK4 peak divergence too large"

    # 3. Izhikevich 2D spiking
    iz = mm.simulate_izhikevich_2d(I_ext=10.0)
    assert len(iz["spikes"]) >= 4

    # 4. STDP & STP
    stp = mm.simulate_stdp_and_stp(dt_ms=10.0, U=0.45)
    assert stp["dw_pct"] > 20.0 and 0.4 < stp["ppr"] < 0.95

    # 5. DDM analytical vs Monte Carlo
    ddm = mm.simulate_ddm(mu=1.2, B=1.0, sigma=1.1, n_trials=1500)
    assert abs(ddm["p_analytic"] - ddm["p_empirical"]) < 0.04

    # 6. Dopamine TD-RL backward shift & omission dip
    td_learn = mm.simulate_td_rl(target_trial=80, omit_probe=False)
    td_omit = mm.simulate_td_rl(target_trial=80, omit_probe=True)
    assert td_learn["delta"][5] > 0.3 and td_omit["delta"][22] < -0.5

    # 7. Ring Attractor bump persistence & angular decoding
    ring = mm.simulate_ring_attractor(J1=3.8, J0_neg=1.6, cue_deg=180.0, sigma=0.02)
    assert ring["peak_hz"] > 12.0 and abs(ring["decoded_deg"] - 180.0) < 12.0

    # 8. 3D Wilson-Cowan E-I-A Jacobian analysis
    wc_ping = mm.analyze_wilson_cowan_eia(g=2.4, w_EE=6.5, tau_I=8.0, beta=0.2, I_ext=2.2)
    wc_isn = mm.analyze_wilson_cowan_eia(g=4.5, w_EE=5.0, tau_I=6.0, beta=0.2, I_ext=2.8)
    assert wc_ping["J_full_3d"].shape == (3, 3)
    assert np.all(np.real(wc_isn["eig_3d"]) < 0), "High-g ISN fixed point must be locally stable in full 3D"

    # 9. Campbell Shot-Noise Constant-Mean Variance Scaling
    m1 = mm.compute_campbell_meanfield(K=400, q_nS=0.5)
    m2 = mm.compute_campbell_meanfield(K=200, q_nS=1.0)
    assert abs(m1["mean_G"] - m2["mean_G"]) < 1e-12
    assert abs(m2["var_G"] / m1["var_G"] - 2.0) < 1e-12


if __name__ == "__main__":
    test_content_schemas()
    test_all_9_math_models()
    print("ALL SNOOPURON v7.1 SCIENTIFIC SCHEMA & 9-MODEL NUMERICAL VERIFICATION TESTS PASSED!")
