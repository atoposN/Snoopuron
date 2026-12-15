# Snoopuron

**Snoopuron** (*Snoopy × Neuron*) is a minimalist, zero-backend workspace for neuroscience literature search, structured self-study, biophysical simulation, and local reference management.

Everything runs locally in a single self-contained web app (`docs/index.html`)—deployable in seconds on **GitHub Pages**, runnable locally via Python, or packagable as an offline **Windows Desktop App (`.exe`)**.

## Overview

| Module | What It Does |
| ----- | ----- |
| **Paper Search & Idea Cards** | Queries **PubMed**, **OpenAlex**, **bioRxiv / medRxiv / arXiv**, **Crossref**, and **125 curated books & classics** in parallel; exports local Idea Cards as `.png` / `.md` / `.json`. |
| **My Zotero Library** | Captures papers by **DOI / PMID / URL**, stores local `.pdf` files in browser `IndexedDB` with automatic DOI extraction, syncs `.bib` / `.ris` / `.rdf`, and pairs PDFs with a **Split-Screen Note Reader**. |
| **Selection Translator (`译`)** | Built-in neuroscience glossary + live EN ↔ ZH selection translation with speech playback, plus a **Plugin Mode** compatible with Immersive Translate, Saladict, and DeepL (formulas protected from translation). |
| **Open Course & Knowledge Cards** | **30-node Learning Tree** across 5 progressive branches, **84 textbook-structured flashcards**, and **17 free full-text open-access textbooks** with offline KaTeX typography. |
| **Interactive Math Lab** | **9 browser simulators** with plain-language guides: GHK/RC membrane, 4-ODE Hodgkin–Huxley, 2D phase planes, STDP, Drift-Diffusion, Dopamine TD-RL, Ring Attractor, E/I rhythms, and Mean-Field shot noise. |
| **Encrypted Notes** | **Blank by default** when signed out; local accounts encrypt personal Markdown & LaTeX notebooks in-browser with `AES-256-GCM` and portable `.snoopuron.enc` backups. |

## Quick Start

### 1. GitHub Pages (Zero Backend)

1. Push this repository to GitHub (keep `docs/index.html` at the repository root's `docs/` path).

2. In **Settings → Pages**, deploy via **GitHub Actions** or select branch `main` + folder `/docs`.

### 2. Local Python Workspace

```
python app.py

```

Opens Snoopuron at `http://127.0.0.1:8765` and mirrors workspace state automatically under `./data/`.

### 3. Windows Desktop App (`.exe`)

Double-click `build_windows.bat` (requires [Node.js LTS](https://nodejs.org/)) or run the **Build Snoopuron Windows Installer** workflow in GitHub Actions to generate standalone `Setup.exe` and `Portable.exe` builds.

## Privacy & Data Model

* **Zero Server Uploads**: Account vaults (`AES-256-GCM`), local PDFs (`IndexedDB`), and optional API keys live strictly inside your own browser or local disk.

* **Clean Public Default**: Unauthenticated web sessions start with an empty notes and personal Zotero state—no personal data is bundled in the public code.

* **Git Safety**: `.gitignore` excludes `*.snoopuron.enc`, `My-Private-*.json`, and local workspace state files by default.

## Repository Layout

```
Snoopuron/
├── docs/               # Self-contained GitHub Pages web app (index.html, PWA manifest, sw.js)
├── app.py              # Zero-dependency local Python desktop server
├── electron-main.js    # Electron desktop shell & local disk storage mirror
├── build_windows.bat   # One-click Windows .exe installer builder
└── .github/workflows/  # Automated GitHub Pages deploy & Windows .exe CI builds

```

## License

Released under the [MIT License](./LICENSE).
