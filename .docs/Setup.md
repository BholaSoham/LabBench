# LabBench — Development Environment and Setup Guide

**An Interactive Computational Physics Laboratory** · *Experiment. Simulate. Understand.*

| Field | Value |
|---|---|
| Document | `Setup.md` |
| Version | 0.1.0-draft |
| Date | 15 November 2026 |
| Status | Draft for owner review |
| Related | [PRD.md](PRD.md) · [Architecture.md](Architecture.md) · [Plan.md](Plan.md) |

This guide describes the **existing** environment. It does not ask you to recreate anything that already exists. All commands run in the macOS Terminal (zsh) from the project root `LabBench/` unless stated otherwise.

---

## 1. Setup status: completed vs remaining

### 1.1 Completed (reported by the project owner)

| Item | State |
|---|---|
| macOS, Visual Studio Code, project directory `LabBench` | In use |
| Virtual environment `.venv`, created and activated successfully | Done |
| Eight approved dependencies installed | Done |
| Import verification script printed "All imports successful!" | Done — **imports only** |
| `requirements.in` lists the eight approved dependencies | Done |
| `LICENSE` (MIT, copyright holder BholaSoham), `.gitignore` configured | Done |
| Local Git repository with initial commits | Done |
| Private GitHub repository `https://github.com/BholaSoham/LabBench`, pushed to `main` | Done |
| Directories `core/ docs/ interface/ laboratories/ tests/` and `main.py` | Exist; mostly empty |

Versions seen in the verification terminal: SciPy 1.18.1 · SymPy 1.14.0 · Pint 0.26.2 · Matplotlib 3.11.2 · PySide6 6.12.0 · pytest 9.2.0. **NumPy and PyQtGraph versions were not recorded** — capture them with the snapshot in [§9](#9-exact-dependency-snapshot). Do not copy versions from this document into any file as "installed" without checking.

### 1.2 Not verified — do not assume

- A GUI window opening or any PySide6 integration.
- Any simulation, numerical accuracy or scientific validation.
- That `pytest` collects any tests (none exist yet).
- That `.gitignore` contains every entry listed in [§12.2](#122-gitignore).

### 1.3 Remaining setup

| # | Task | Section |
|---|---|---|
| 1 | Generate the exact dependency snapshot into `requirements.txt` | §9 |
| 2 | Write `README.md` (currently empty) | [Plan.md §10](Plan.md) |
| 3 | Place the four documents (proposed: `docs/`) and commit | §10 |
| 4 | Confirm `.gitignore` entries | §12.2 |
| 5 | Configure VS Code interpreter and pytest discovery | §5 |
| 6 | Decide the package layout before code spreads (OQ-017) | [Architecture.md §15](Architecture.md) |
| 7 | Record third-party licence notices before any distribution | [Architecture.md §16](Architecture.md) |

---

## 2. Prerequisites

| Requirement | Notes |
|---|---|
| macOS with Terminal | Primary and only tested platform. |
| Xcode Command Line Tools | Provide `git`. Install with `xcode-select --install` if `git --version` fails. |
| **Python 3.14**, standard (GIL-enabled) build | Approved runtime. **Do not** use Python 3.15 or the free-threaded `python3.14t` build. |
| Visual Studio Code + Microsoft Python extension | Interpreter selection, testing UI. |
| GitHub account with access to the private repo; authentication method | HTTPS with credential helper or token, or SSH. GitHub CLI (`gh`) is optional. |

---

## 3. macOS setup (fresh machine only)

Your current machine is already configured; this section is for reference or a new machine.

1. Install Xcode Command Line Tools: `xcode-select --install`.
2. Install Python 3.14 using **one** method (the method used on your machine is not recorded here — keep using it):
   - the official installer from python.org, **or**
   - Homebrew: `brew install python@3.14`, **or**
   - a version manager (e.g. pyenv or uv).
3. Install VS Code and the Python extension.

---

## 4. Python 3.14 verification

Run these *outside* the venv first (system view), then again *inside* it ([§6](#6-virtual-environment-activation)).

```bash
python3.14 --version          # expect: Python 3.14.x
which python3.14
```

Inside the activated venv:

```bash
python --version              # expect: Python 3.14.x
which python                  # expect: …/LabBench/.venv/bin/python
python -c "import sys; print(sys._is_gil_enabled())"   # expect: True (GIL-enabled build)
python -m pip --version       # expect a path inside .venv
```

If `sys._is_gil_enabled()` prints `False`, you are on a free-threaded build — recreate the environment with the standard interpreter (a project decision, ADR-001).

---

## 5. VS Code setup

1. Open the **`LabBench` folder** (File → Open Folder), not a parent folder.
2. Install the **Python** extension (Microsoft). Pylance is included.
3. Select the interpreter: Command Palette (⇧⌘P) → **Python: Select Interpreter** → choose `./.venv/bin/python`. The status bar should show Python 3.14.x `('.venv')`.
4. Open a new terminal (Terminal → New Terminal). With the interpreter selected, the venv normally activates automatically (prompt prefix `(.venv)`). If not, activate manually ([§6](#6-virtual-environment-activation)).
5. Configure tests: Command Palette → **Python: Configure Tests** → *pytest* → root directory `tests` (or project root). Tests will appear in the Testing panel once any exist.
6. Optional: if you commit editor settings, add a shared `.vscode/settings.json` deliberately; otherwise keep `.vscode/` ignored ([§12.2](#122-gitignore)).

---

## 6. Virtual environment activation

```bash
cd path/to/LabBench
source .venv/bin/activate     # prompt shows (.venv)
deactivate                    # to leave
```

Always use **`python -m pip …`** and **`python -m pytest …`** so the commands bind to the active venv's interpreter.

---

## 7. Dependency installation and verification

### 7.1 Approved dependencies [C]

NumPy · SciPy · SymPy · Pint · Matplotlib · PyQtGraph · PySide6 · pytest (listed in `requirements.in`). Optional/future dependencies (pandas, SQLAlchemy, SQLite/PostgreSQL, FastAPI, PyInstaller) are **not** part of the environment and need a documented justification before being added; Tkinter is not introduced.

### 7.2 Already installed — verification only

Print installed versions (reads package metadata; imports nothing heavy):

```bash
python - <<'EOF'
from importlib.metadata import version
for pkg in ["numpy","scipy","sympy","Pint","matplotlib","pyqtgraph","PySide6","pytest"]:
    print(f"{pkg:12s}", version(pkg))
EOF
```

Check for broken or conflicting packages:

```bash
python -m pip check
python -m pip list
```

Headless Qt import check (confirms the Qt platform layer loads; this is **not** a GUI validation):

```bash
QT_QPA_PLATFORM=offscreen python -c "from PySide6.QtWidgets import QApplication; QApplication([]); print('Qt OK')"
```

Your own verification script ("All imports successful!") remains valid; re-run it whenever the environment changes.

### 7.3 Installing (only if the venv must be rebuilt)

See [§15](#15-reproducible-installation-fresh-clone) — install from the pinned `requirements.txt` once it exists, not from `requirements.in`.

---

## 8. Project structure

```
LabBench/
├── .venv/              # virtual environment (never committed)
├── core/               # shared scientific infrastructure        — empty/mostly empty
├── docs/               # documentation (proposed home of the four documents)
├── interface/          # PySide6 application                      — empty/mostly empty
├── laboratories/       # one package per physics lab              — empty/mostly empty
├── tests/              # pytest suites                            — empty/mostly empty
├── .gitignore
├── LICENSE             # MIT
├── main.py             # entry point — not implemented
├── README.md           # empty — to be written
├── requirements.in     # eight approved top-level dependencies
└── requirements.txt    # empty — snapshot to be generated (§9)
```
Role of each directory: [Architecture.md §1 and §18](Architecture.md). A `pyproject.toml` is not assumed to exist (OQ-017).

---

## 9. Exact dependency snapshot

**Why:** `requirements.in` names top-level packages without versions, so installing from it later may fetch different versions. `requirements.txt` should record the *exact* versions (including transitive dependencies) that you have verified, enabling reproducible installs and trustworthy run records (NFR-103).

**When:**
1. **Now**, in the current verified environment (before any code depends on it).
2. After **every deliberate dependency change** (add, upgrade, remove) and its tests.
3. At **each milestone close** and **before the CiP X submission** ([Plan.md §12](Plan.md)).
Never snapshot an environment you have not verified; never upgrade silently (Python 3.14 stays).

**Method A — `pip freeze` (no extra tooling; simplest):**

```bash
source .venv/bin/activate
python -m pip check                      # must report no broken requirements
python -m pip freeze > requirements.txt
git diff requirements.txt                # review before committing
```
Caveat: `pip freeze` lists everything installed in the venv, so keep the venv clean (only project dependencies).

**Method B — pip-tools (resolves from your existing `requirements.in`):**

```bash
python -m pip install pip-tools          # a development tool, not a project dependency
pip-compile requirements.in -o requirements.txt
```
Caveat: this *re-resolves* versions and may differ from what you have verified; compare against `pip list` and re-verify. The `.in` naming suggests Method B was anticipated, but the choice is open (OQ-015).

After either method, confirm the snapshot installs in a **throwaway** venv ([§15](#15-reproducible-installation-fresh-clone)) before relying on it. Wheels are platform-specific (Apple Silicon vs Intel): a snapshot made on one architecture may need regenerating on another.

---

## 10. Git configuration

The repository already exists. **Do not run `git init` or `gh repo create`.** Verify instead:

```bash
git status
git branch --show-current          # expect: main
git remote -v                      # expect origin → https://github.com/BholaSoham/LabBench(.git)
git log --oneline -5
git config user.name
git config user.email
```

If identity is missing:

```bash
git config --global user.name  "Your Name"
git config --global user.email "your-github-email"
```

### 10.1 GitHub remote configuration

`origin` should already point at the repository. Only if it is wrong:

```bash
git remote set-url origin https://github.com/BholaSoham/LabBench.git
```
Authentication: HTTPS (macOS Keychain credential helper with a personal access token, or `gh auth login`) **or** SSH (then use the SSH URL). Never commit tokens or keys.

---

## 11. Private repository workflow

**Visibility is private and stays private during development [C].** Verify in GitHub → repository Settings → General → Danger Zone area (visibility shown there), or with `gh repo view --json visibility` if `gh` is installed. Do not change visibility as part of any setup step.

Proposed day-to-day flow [P] (detail in [Plan.md §11](Plan.md)):

```bash
git switch main && git pull
git switch -c feature/m1-projectile-ideal   # one branch per milestone/task
# … work, run tests …
git add <specific files>
git commit -m "Add ideal projectile analytical solution"
git push -u origin feature/m1-projectile-ideal
# open a pull request on GitHub into main; merge when tests pass
```
- Review `git status` and `git diff --staged` before every commit.
- Commit documentation and code separately where practical.
- Branch-protection rules on private repositories may depend on your GitHub plan — verify before relying on them.
- Public release is a separate, later, explicit decision.

---

## 12. MIT licence and `.gitignore`

### 12.1 Licence
`LICENSE` contains the MIT licence with BholaSoham as copyright holder. It covers **original LabBench code only**. Third-party dependencies retain their own licences (notably PySide6 — see [Architecture.md §16](Architecture.md)). Do not describe the dependency set as MIT.

### 12.2 `.gitignore`
Already configured; **verify** it contains (at minimum):

| Entry | Why |
|---|---|
| `.venv/` | Environment is reproducible from `requirements.txt`, never committed. |
| `__pycache__/`, `*.pyc` | Bytecode. |
| `.pytest_cache/` | Test cache. |
| `.DS_Store` | macOS metadata. |
| `.vscode/` (or deliberately shared settings) | Editor state. |
| `*.egg-info/`, `build/`, `dist/` | Packaging output (future). |
| Local experiment outputs / exports you do not want versioned | Decide per folder. |

Check that nothing unwanted is tracked: `git ls-files | head -50`, and `git check-ignore -v .venv`.

---

## 13. Running the application (once implemented)

`main.py` exists but the application is **not implemented**; the commands below are the intended entry points, **not currently functional**.

```bash
source .venv/bin/activate
python main.py
```
On macOS the app is launched from the terminal/VS Code; no packaging exists yet (PyInstaller is deferred).

---

## 14. Running pytest

```bash
source .venv/bin/activate
python -m pytest              # all tests
python -m pytest -v           # verbose
python -m pytest -m "not slow"    # once markers exist (Architecture.md §11)
python -m pytest tests/core   # one area
```
With no tests present, pytest reports "no tests ran" and exits with code 5 — this is expected now and is **not** evidence that anything passed. GUI-related tests should use the offscreen platform: `QT_QPA_PLATFORM=offscreen python -m pytest -m gui`.

---

## 15. Reproducible installation (fresh clone)

For a new machine, a CI runner, or verifying the snapshot (use a **throwaway directory** if testing on the same machine; never delete your working `.venv` to "test"):

```bash
git clone https://github.com/BholaSoham/LabBench.git     # private: requires authentication
cd LabBench
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt                # after the snapshot exists
python -m pip check
python -m pytest
```
Notes:
- `pip install -r requirements.in` installs **unpinned latest versions** and is *not* reproducible; use it only as an interim fallback and re-verify.
- Confirm Python 3.14 (GIL-enabled) with [§4](#4-python-314-verification) before installing.
- After install, run the version check in [§7.2](#72-already-installed--verification-only) and compare with the snapshot.

---

## 16. Troubleshooting

| Symptom | Likely cause | Action |
|---|---|---|
| `ModuleNotFoundError` for a package you installed | Venv not active / wrong interpreter | `which python` must point into `.venv`; reselect the interpreter in VS Code; use `python -m pip`. |
| `pip` installs to the wrong place | Plain `pip` bound to another Python | Use `python -m pip`. |
| `python3.14: command not found` | Python 3.14 not on PATH | Reinstall via your chosen method; check `which -a python3.14`; open a new terminal. |
| `sys._is_gil_enabled()` prints `False` | Free-threaded build in use | Recreate the venv from the standard interpreter. |
| No matching wheel / build error on install | Package lacks a wheel for Python 3.14 or your architecture | Check `python -m pip debug --verbose`; **do not silently downgrade Python or change the stack** — raise it as a project decision. |
| Qt error: platform plugin "cocoa" not found | Broken or mixed Qt install | Reinstall PySide6 inside the venv; avoid installing PyQt alongside PySide6. For headless runs use `QT_QPA_PLATFORM=offscreen`. |
| PyQtGraph picks the wrong Qt binding | Multiple Qt bindings installed | Remove the extra binding, or set `PYQTGRAPH_QT_LIB=PySide6`. |
| Matplotlib window/backends conflict with Qt | Backend mismatch | Use a Qt-compatible backend when embedding in PySide6; use the non-interactive `Agg` for tests/exports. |
| VS Code does not discover tests | Wrong interpreter or test root; no tests exist | Re-run Python: Select Interpreter / Configure Tests; check the Testing panel output. |
| `git push` rejected or asks for credentials repeatedly | Authentication method | Use a personal access token with the Keychain helper, `gh auth login`, or SSH. |
| `.venv` showing in `git status` | Not ignored | Add `.venv/` to `.gitignore`; if already tracked, `git rm -r --cached .venv` (review first). |
| `pip check` reports conflicts | Inconsistent environment | Resolve before snapshotting; do not snapshot a broken environment. |

If a problem persists, record exact command, full error text, `python --version`, `which python`, and `pip list` — essential for reproducing issues (NFR-103).
