# Snoopuron

**Snoopuron** (*Snoopy × Neuron*) — *From biological mechanisms and experimental evidence to computational models and testable hypotheses.*

A minimalist, local-first knowledge and research workbench for neuroscience. Everything deploys effortlessly as a static web app (`docs/index.html`) on **GitHub Pages**, runs locally via Python, or packages as an offline **Windows Desktop App (`.exe`)**, backed by auditable modular data and model verification scripts under `src/` and `tests/`.

## Overview

| Module | What It Does |
| ----- | ----- |
| **Paper Search & Provenance Idea Cards** | Queries **PubMed**, **OpenAlex**, **bioRxiv / medRxiv / arXiv**, **Crossref**, and **125 curated books & classics** in parallel; synthesizes 5-tier provenance-separated Idea Cards (strictly distinguishing source findings from generated hypotheses) with `.png` / `.md` / `.json` export. |
| **Global Open-Course Hub & Knowledge Cards** | Curates **16 official global Neuroscience Open Courses** (MIT OCW `9.01` / `9.40` / `9.13`, HarvardX `MCB80x`, Stanford, EPFL *Neuronal Dynamics*, Neuromatch Academy *CompNeuro* & *NeuroAI*, BU, UCL *Neuropixels*, Allen Institute, IBL), paired with **44 structured concept synthesis cards** (*Liqun Luo 2e* + *Dayan & Abbott* + custom cards) and **17 free full-text open-access textbooks**. |
| **Interactive Math Lab (9 Verified Models)** | **9 browser simulators** across 5 biophysical scales (GHK/RC membrane, 4-ODE Hodgkin–Huxley, 2D phase planes, STDP & Tsodyks–Markram STP, Drift-Diffusion, Dopamine TD-RL, Ring Attractor, 3D Wilson–Cowan E/I/A with 2D fast vs. 3D full Jacobian analysis, and Campbell shot-noise) with **1-to-1 verified Python (`.py`) export** and a live **Numerical Convergence Suite**. |
| **Developmental Evidence Matrix** | **10 single-study, 8-layer structured Evidence-to-Model records (`EV-001`–`EV-010`)** recording primary DOIs, exact Figure/Table locations, Animal *N* vs. cell *n*, SD vs. SEM, and separate **Experimental Evidence Quality** vs. **Model Mapping Confidence** ratings. |
| **Lab Protocols & Mouse Viral Site Search** | **16 literature-based method guides** (including quantitative ImageJ CTCF vs. area-normalized fluorescence QC, Golgi-Cox, Sleep Scoring κ, Suite2p, and EEG PSD), **15 verified OA PMC mouse viral injection benchmarks (Adult >= P60)** + live Europe PMC XML search, and a 5-dimension Viral/Opto Specificity Planner. |
| **My Zotero, PDFs & Dual Backup** | **Blank notes workspace by default** when signed out; local accounts encrypt personal notebooks with `AES-256-GCM` (`.snoopuron.enc` vault export) alongside full workspace `.json` archive backup & restore (including `IndexedDB` local PDF attachments). |

## Quick Start

### 1. GitHub Pages (Zero Backend)

1. Push this repository to GitHub (keep `docs/index.html` at the repository root's `docs/` path).
2. In **Settings → Pages**, deploy via **GitHub Actions** or select branch `main` + folder `/docs`.

### 2. Local Python Workspace & Scientific Verification Suite

```bash
python app.py
python tests/verify_models_and_data.py
```

### 3. Windows Desktop App (`.exe`)

Double-click `build_windows.bat` (requires [Node.js LTS](https://nodejs.org/)) or run the **Build Snoopuron Windows Installer** workflow in GitHub Actions to generate standalone `Setup.exe` and `Portable.exe` builds.

## Privacy & Network Transparency

* **Zero Snoopuron Backend**: Personal notes, `AES-256-GCM` vaults, and `IndexedDB` PDFs remain strictly inside your browser or local disk.
* **Network Disclosure**: The online web build loads static UI libraries (Tailwind, KaTeX, Chart.js, Lucide) from public CDNs on startup (use `scripts/bundle_offline_vendor.js` for a 100% offline bundle). Outbound API requests occur only when you run scholarly searches, invoke selection translation, or configure your own optional BYOK LLM API key.
* **Git Safety**: `.gitignore` excludes `*.snoopuron.enc`, `My-Private-*.json`, and local workspace state files by default.

## Repository Layout

```text
Snoopuron/
├── docs/               # Self-contained GitHub Pages web app (index.html, PWA manifest, sw.js)
├── src/
│   ├── content/        # Independently auditable JSON datasets (open_courses, knowledge_cards, evidence_ledger)
│   └── models/         # Standalone verified Python implementations of all 9 Math Lab neural models
├── tests/              # Numerical convergence, Jacobian & scientific schema verification suite
├── app.py              # Zero-dependency local Python desktop server
├── electron-main.js    # Electron desktop shell & local disk storage mirror
└── .github/workflows/  # Automated GitHub Pages deploy & Windows .exe CI builds
```

## License

Released under the [MIT License](./LICENSE).
