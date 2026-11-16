# LabBench — Software Architecture Document

**An Interactive Computational Physics Laboratory** · *Experiment. Simulate. Understand.*

| Field | Value |
|---|---|
| Document | `Architecture.md` |
| Version | 0.1.0-draft |
| Date | 15 November 2026 |
| Status | Draft for owner review |
| Related | [PRD.md](PRD.md) · [Setup.md](Setup.md) · [Plan.md](Plan.md) |

Labels follow the PRD: **[C]** confirmed, **[P]** proposed, **[F]** future, **[Q]** open question (register in [PRD §17](PRD.md)).

> **Status:** this is a *design*. As of 15 November 2026 nothing described here is implemented; only environment imports have been verified. No code is included or implied to exist.

---

## 1. Architectural overview

LabBench is a **single-process, Python 3.14 desktop application** [C]. Its architecture has one organising idea: **scientific computation is a headless library; the GUI is a thin client of it** [C].

- `core/` — shared, GUI-free scientific infrastructure: units, constants, numerical methods, the laboratory contract, experiment records, validation helpers.
- `laboratories/` — one self-contained package per physics laboratory (model, analytical references, derived quantities). GUI-free.
- `interface/` — PySide6 application: Explore and Experiment mode controllers, lab views, plots. Contains **no physics**.
- `tests/` — pytest suites mirroring the layers, including scientific validation.
- `docs/` — these four documents, model cards, the bibliography.

There are no services, no network protocols, no database and no plug-in framework in the first release [C/P].

---

## 2. Architectural principles

| # | Principle | Source |
|---|---|---|
| AP-1 | **Scientific accuracy is a first-class architectural driver.** Structure exists to make models documented, testable and traceable. | C |
| AP-2 | **Separate computation from interface.** `core/` and `laboratories/` never import Qt, PyQtGraph or Matplotlib. | C |
| AP-3 | **One implementation of each physical model**, used by both Explore and Experiment modes. | C |
| AP-4 | **Modularity:** a laboratory depends on `core/` only, never on another laboratory. | C |
| AP-5 | **Reuse by extraction:** write a utility inside the first lab that needs it; promote it to `core/` when a *second* lab needs it. Avoids speculative abstraction. | P |
| AP-6 | **Lean:** no new dependency, file or layer without a demonstrated need. | C |
| AP-7 | **Explicit over implicit:** configurations, units, assumptions and solver settings are visible data, never hidden defaults. | C |
| AP-8 | **No silent failure:** warnings and errors travel with the result; nothing is clamped or corrected quietly. | P |
| AP-9 | **Reproducible by construction:** a run is a pure function of its configuration and environment. | C |
| AP-10 | **Design for extension, build for now:** extension points are documented ([§17](#17-future-extension-points)) but not pre-implemented. | C |

---

## 3. High-level system architecture

```mermaid
flowchart TB
    subgraph IF["interface/ — PySide6 desktop UI (no physics)"]
        HOME["Home / lab selector"]
        EXP["Explore Mode controller"]
        XPM["Experiment Mode controller"]
        VIEWS["Lab views and plots\n(PyQtGraph interactive, Matplotlib static)"]
    end

    subgraph LABS["laboratories/ — one package per lab (no Qt)"]
        PM["projectile"]
        PD["pendulum"]
        GR["gravitational"]
        WV["wave"]
        EF["electric_field"]
    end

    subgraph CORE["core/ — shared scientific infrastructure (no Qt)"]
        CON["lab contract + registry"]
        UNI["units + constants"]
        NUM["numerical methods"]
        REC["experiment records (save/load)"]
        VAL["validation helpers"]
    end

    EXT["NumPy · SciPy · SymPy · Pint"]
    FS[("Local files\n(JSON configs, exports)")]

    HOME --> EXP
    HOME --> XPM
    EXP --> VIEWS
    XPM --> VIEWS
    EXP --> CON
    XPM --> CON
    XPM --> REC
    CON --> LABS
    LABS --> NUM
    LABS --> UNI
    LABS --> VAL
    NUM --> EXT
    UNI --> EXT
    REC --> FS
```

**Allowed dependency direction (enforced by an automated import test, [P]):**

```
interface  →  laboratories  →  core  →  NumPy / SciPy / SymPy / Pint
interface  →  core
```
Never the reverse; laboratories never import each other; `core/` never imports a laboratory (labs register with the contract/registry).

---

## 4. Dependency responsibilities

The initial eight dependencies are fixed [C]. Each has a defined role *and* a defined boundary.

| Dependency | Responsibility | Used in | Boundary / rule |
|---|---|---|---|
| **NumPy** | Arrays, vectors, vectorised numerics. | core, labs | Float64 SI arrays inside numerical kernels. |
| **SciPy** | ODE solvers (`solve_ivp`), special functions (e.g. elliptic integrals for pendulum reference), numerical utilities. | core, labs, tests | Solver tolerances are not accuracy claims (SCI-014). |
| **SymPy** | Symbolic derivation (Lagrangian mechanics, equation checking), `sympy.physics.mechanics`. | derivation scripts, tests, model-card support | Not in hot numerical paths; not imported at application start-up; `lambdify`-style conversion to NumPy for runtime ([Q] see ADR-009). |
| **Pint** | Physical units, conversion, dimensional checks. | core boundary (input/output) | One shared registry; not used inside tight solver loops (ADR-003). |
| **Matplotlib** | Static plots, validation/convergence figures, exports. | interface, tests/reports | Never in `core/` or `laboratories/`. |
| **PyQtGraph** | Interactive, real-time plots in the GUI. | interface | Consumes `Result` data only. |
| **PySide6** | Desktop GUI, navigation, controls, threading primitives. | interface only | Licence review before distribution (§16). |
| **pytest** | Unit, validation, regression, convergence and GUI-smoke tests. | tests | Markers define test classes (§11). |

**Not in the first release [C]:** pandas, SQLAlchemy, SQLite/PostgreSQL, FastAPI, PyInstaller, Tkinter. Any addition requires a documented, demonstrated need and owner approval (AP-6).

---

## 5. Separation of computation and interface; Explore and Experiment architecture

### 5.1 The rule

Anything that changes a number a user may read — integration, field evaluation, field-line tracing, energy calculation, unit conversion, derived quantities, comparison against references — is **core/lab code**. The interface only *arranges, draws and collects* data. Examples at the boundary:

| Computation | Where it lives | Why |
|---|---|---|
| Electric field-line tracing | `laboratories/electric_field` | It is numerical integration; the plot only draws the polylines. |
| Energy-drift indicator | `core/validation` helpers / lab diagnostics | It is a reported number. |
| Mapping data to pixels, colours, zoom | `interface/` | Presentation only; must not alter values (SCI-017). |

### 5.2 One pipeline, two modes

```mermaid
flowchart LR
    U["User input"] --> C{"Mode controller"}
    C -->|Explore| E["Ephemeral configuration"]
    C -->|Experiment| X["Persistent configuration\n(schema-versioned)"]
    E --> L["Lab contract: validate → run"]
    X --> L
    L --> R["Result\n(arrays + units + diagnostics + warnings)"]
    R --> V["Views: plots, values, physics panel"]
    X --> RR["Run record (config + provenance)"]
    RR --> F[("File")]
```

| Aspect | Explore | Experiment |
|---|---|---|
| Configuration lifetime | Ephemeral | Persisted, versioned |
| Scientific code path | **Identical** | **Identical** |
| Run trigger | Parameter change / play | Explicit "Run" |
| Extras | Light diagnostics | Provenance, save/load, (R2) comparison |

The two controllers differ only in *session management*; both call the same lab contract (AP-3).

---

## 6. Laboratory module architecture

### 6.1 Layout [P]

Created **on demand**, not pre-scaffolded (AP-5/AP-6):

```
laboratories/
  <lab>/
    model        — parameter specs, defaults, ranges, units, equation metadata
    analytical   — closed-form reference solutions (also shown in-app, FR-015)
    simulate     — run logic using core numerical methods
    quantities   — derived quantities (range, energy, period, …)
tests/laboratories/<lab>/   — unit + validation tests
docs/laboratories/<lab>.md  — model card
```

### 6.2 The laboratory contract [P]

Every lab presents the same narrow interface to the application. Conceptual responsibilities (not code):

| Responsibility | Description |
|---|---|
| Describe | Lab identity, model variants, **parameter specifications** (name, symbol, unit, range, default), model-card reference. |
| Validate | Check a configuration (types, units/dimensions, ranges, validity domain) and return explicit errors/warnings. |
| Run | Pure function: configuration → `Result`. No GUI, global state or hidden randomness. |
| Reference | Optionally supply the analytical/reference solution for comparison. |
| Diagnose | Report invariants and error indicators (e.g. energy error). |

A small **registry** in `core/` lets the interface discover labs without importing them by name.

### 6.3 Core data concepts [P]

| Concept | Contents |
|---|---|
| Parameter specification | name, symbol, unit, min/max, default, description, provenance of default. |
| Configuration | model id + version, parameter values with units, initial conditions, solver settings, schema version. |
| Result | Output arrays with units, derived quantities, solver metadata (method, tolerances, status, evaluation counts), diagnostics, warnings. |
| Run record | Configuration + environment provenance + (optionally) summary of the result. |

### 6.4 Model card (SCI-009)

`docs/laboratories/<lab>.md`: governing equations; parameters; initial conditions; assumptions; numerical method and rationale; error considerations; validation test list with status; references (with source class); limitations; model version. A model with no validation tests is shown as **Unvalidated** (FR-010).

---

## 7. Reusable simulation engine and numerical computation layer

`core/` grows **only** as labs need it. Two computational patterns are expected:

| Pattern | Labs | Shared needs |
|---|---|---|
| **A — Initial-value-problem trajectories** | Projectile, Pendulum, Gravitational | ODE integration wrappers, event detection, dense output, invariant monitoring, method/tolerance recording. |
| **B — Field/waveform evaluation on grids** | Electric Field, Wave | Vectorised grid evaluation, singularity masking, contour/vector data preparation. |

### 7.1 Numerical methods and rationale [P]

| Need | Method | Rationale (to be formalised in model cards) |
|---|---|---|
| General trajectories | SciPy `solve_ivp`; explicit Runge–Kutta (default RK45), high-accuracy option (DOP853) | Adaptive error control, event detection (ground impact), dense output for smooth playback. Stiff methods only if a model demands them. |
| Projectile ground impact | `solve_ivp` events | Flight time/range without a post-hoc root guess. |
| Long-term orbits | **Symplectic fixed-step integrator** (e.g. velocity-Verlet/leapfrog; higher-order option later) — *implemented in `core/`, since SciPy provides none* | Bounded energy error for Hamiltonian systems (with fixed step) vs secular drift in general-purpose methods; **a custom integrator carries its own validation burden** (order-of-convergence, Kepler comparison). Adaptive step-size changes can destroy symplectic behaviour and must be disclosed if offered. |
| Pendulum references | `scipy.special` elliptic integrals | Independent exact-period reference. |
| Double-pendulum EOM | SymPy Euler–Lagrange derivation → NumPy-callable form | Removes hand-derivation error; cross-checked by energy conservation and independent derivation. |
| Electric field/potential | Direct vectorised Coulomb summation (O(N·grid)) | Exact for point charges; no approximation beyond finite precision. |
| Field lines | Integrate dr/ds = **E**/|**E**| with termination at charges, domain edge and masks | Disclosed as numerical; step control documented. |
| Waves | Closed-form evaluation of the linear model; superposition by summation | No discretisation error for the analytic model; a finite-difference PDE solver (with its stability constraint) is [F]. |
| N-body forces | Vectorised pairwise summation | O(N²); N limit from benchmarks (OQ-013). |

Default tolerances/step sizes are **[Q] to be established by convergence studies**, not asserted here (SCI-014).

### 7.2 What the numerical layer must expose

Method name/version, tolerances or step size, solver status/message, function-evaluation counts, and invariant/error diagnostics — all copied into the `Result`, and from there into the UI and run record (FR-009).

---

## 8. Scientific constants and unit management

### 8.1 Units [P]

- **SI is the default and internal system** [C].
- **One Pint registry**, created in `core/`; labs and interface import it, never create their own.
- **Boundary rule (ADR-003):** Pint quantities are used where values enter and leave the system (UI input, configuration files, displayed output, dimensional checks). Inside solver kernels, values are plain float64 SI numbers; the lab's contract guarantees conversion in and out. Rationale: Pint wrapping in inner loops is costly and complicates SciPy interoperability; dimensional safety is enforced at the boundary where mistakes happen.
- Parameter specs carry units; mismatched dimensions are configuration errors.

### 8.2 Constants [C/P]

- Initial reference dataset: **NIST 2022 CODATA** [C]. Each constant records value, standard uncertainty, unit, exact/measured flag, edition, source URL and transcription date (SCI-011).
- **Single provider (ADR-004, [Q] OQ-007):** one module in `core/` is the only place constants are obtained. Candidate implementations: hand-transcribed from NIST (most traceable) with a test comparing against another source; or wrapping `scipy.constants` after verifying which CODATA edition the installed SciPy contains. Three competing constant sources (own module, SciPy, Pint's defaults) must not coexist.
- Constants with uncertainty (e.g. G, ε₀) carry that uncertainty into disclosures; exact (defined) constants are marked as such.
- Non-CODATA data (planetary masses, air density, body gravities) are **not** constants of this module and require a sourced dataset (OQ-006).

---

## 9. Data management strategy

**No database in the first release [C].**

| Data | Storage [P] | Notes |
|---|---|---|
| Experiment configuration / run record | Versioned, human-readable text (proposed **JSON**), one file per experiment | Diff-friendly; schema version field; safe parser only (§13). Location: user-chosen folder ([Q] OQ-008). |
| Exported results | Arrays + metadata in an open format using NumPy/stdlib (e.g. `.npz`, CSV via the standard library) | **No pandas** unless a demonstrated need appears. |
| Exported figures | PNG/SVG/PDF via Matplotlib | Provenance in file metadata where practical. |
| Constants, parameter defaults | Python data inside `core/` and each lab | Version-controlled with provenance. |
| Model cards, bibliography | Markdown in `docs/` | Reviewed with code. |

Python's standard-library `sqlite3` makes SQLite a zero-dependency option later if saved-experiment volume or querying genuinely demands it (**[F]**); PostgreSQL/SQLAlchemy remain a server-side future concern (browser/multi-user).

---

## 10. Visualisation layer

| Library | Role | Constraint |
|---|---|---|
| **PyQtGraph** [C] | Interactive, real-time plots and animation in Explore Mode (trajectories, phase space, vector/scalar fields, waves). | Draws `Result` arrays; no physics. |
| **Matplotlib** [C] | Static scientific figures: validation/convergence plots, exports, publication-quality output; may be embedded in Qt via its Qt backend where convenient. | Not used for live animation; never in `core/`. |

Rules (SCI-017):

1. Plots receive arrays from a `Result`; they **never recompute** physics.
2. Any transformation for display (decimation, colour mapping, clipping, masking) is minimal and disclosed.
3. Axes, units and scale are always shown; time-scaling in animations is disclosed.
4. Equations/visual-interpretation text lives in the Physics panel (FR-007).
5. To avoid duplicate logic across the two libraries, each plot type is a thin function over `Result`; shared data preparation (e.g. field-line polylines) stays in the lab.

---

## 11. Validation and testing architecture

### 11.1 Test classes (pytest markers [P])

| Marker | Purpose | Layer |
|---|---|---|
| *(none)* | Unit tests of functions, units, parsing | — |
| `validation` | Compare against analytical/reference/invariant | Mathematical, physical |
| `convergence` | Error vs tolerance/step size, order checks | Numerical |
| `visual` | Plot data equals `Result` data; labels/units present | Visual |
| `gui` | Smoke tests with an offscreen Qt platform | Integration |
| `slow` | Long-horizon runs (e.g. orbital drift) excluded from the default quick run | — |

### 11.2 Layout and principles

```
tests/
  core/                 units, constants, integrators, records, import-boundary test
  laboratories/<lab>/   unit + validation + convergence tests
  interface/            gui smoke + visual-validation tests
```

- **Independence (SCI-021):** a validation test must not merely re-implement the code under test. Use closed forms, conservation laws, library special functions (e.g. elliptic integrals), published worked values.
- **Justified tolerances (SCI-019):** each tolerance is documented with its reason.
- **Single failure story:** tests report *what* invariant or reference failed and by how much.
- GUI-testing library choice is [Q] OQ-016; baseline is plain pytest with an offscreen Qt platform.

### 11.3 Planned validation per laboratory (**none implemented yet**)

| Lab | Mathematical | Numerical | Physical | Visual |
|---|---|---|---|---|
| Projectile | Closed forms for ideal and linear drag; limit b→0 recovers ideal | Error shrinks as tolerances tighten; event-time accuracy | Zero-gravity limit; launch-angle symmetry; drag never increases mechanical energy | Trajectory data equals `Result`; units labelled |
| Pendulum | Symbolic vs independent derivation (double) | Convergence; method comparison | Undamped energy conservation; small-angle agreement; elliptic-integral period | Energy plot data = diagnostics |
| Gravitational | Kepler relations; force symmetry (Newton's third law) | Order of convergence; symplectic vs non-symplectic drift | Energy, momentum, angular momentum monitoring; Kepler period | Orbit data = `Result`; drift plot = diagnostics |
| Wave | v = fλ; superposition identity; standing-wave nodes | Evaluation resolution effects | Mode frequencies of a bounded string | Waveform arrays = `Result` |
| Electric | Coulomb scaling; superposition; **E** = −∇V check | Gradient-check tolerance; field-line step control | Symmetry cases; zero-field points; Newton's third law for forces | Mask regions disclosed; contour data = `Result` |

---

## 12. Data flow and error handling

### 12.1 Data flow (single run)

```mermaid
sequenceDiagram
    participant U as User
    participant IF as interface (mode controller)
    participant LC as Lab contract (core)
    participant LB as Lab (model + simulate)
    participant NM as Numerical methods
    participant VW as Views
    U->>IF: change parameter / press Run
    IF->>LC: configuration (values with units)
    LC->>LB: validate(configuration)
    LB-->>LC: errors / warnings
    alt valid
        LC->>LB: run(configuration)
        LB->>NM: integrate / evaluate (SI floats)
        NM-->>LB: arrays + solver metadata
        LB-->>LC: Result (units, diagnostics, warnings)
        LC-->>IF: Result
        IF->>VW: render (no recomputation)
    else invalid
        LC-->>IF: explicit error messages
    end
```

### 12.2 Error taxonomy [P]

| Class | Example | Behaviour |
|---|---|---|
| Configuration error | Wrong dimension, out-of-range value | Run refused; specific message; no clamping. |
| Validity-domain warning | Parameters outside the model's stated domain | Run allowed; warning attached to the `Result`. |
| Numerical error | Solver failure, non-finite values, step collapse | Run flagged failed; solver message surfaced; partial data labelled as such. |
| Diagnostic warning | Energy error above the documented threshold; close encounter | Result retained; warning shown with the plot. |
| Environment/IO error | Unreadable or incompatible experiment file | Load refused with reason; nothing partially applied. |
| Internal error | Bug | Logged with context; non-crashing user message. |

Errors and warnings are data in the `Result`, so tests can assert on them.

---

## 13. Reproducibility, performance and security

### 13.1 Reproducibility
Runs are pure functions of configuration + environment (AP-9). The run record stores configuration, schema/model versions, and environment provenance (NFR-101…107). Bitwise identity across platforms/library versions is **not** promised; chaotic systems are documented as sensitive. The dependency snapshot ([Setup.md §9](Setup.md)) supports environment reproduction.

### 13.2 Performance [P]
- Vectorise with NumPy; avoid Python-level per-particle/per-point loops in hot paths.
- Precompute a trajectory then **play it back** (dense output) rather than integrating inside the frame loop, except where interaction demands.
- Keep GUI responsive: long runs execute off the GUI thread (policy [Q] OQ-011).
- No premature acceleration (no Numba/Cython/C extension — not approved dependencies); measure first (Prototype 001, OQ-012).
- The free-threaded Python build is **not** used [C].

### 13.3 Security [P]
Local single-user desktop app; the relevant risks are small but real:

- Experiment files are untrusted input: safe format (JSON), schema validation, no `pickle`, no `eval`/`exec` of file contents.
- **Future custom-model/expression input** (sandbox layer) is a code-execution risk; SymPy's string parsing is not a safe sandbox by default — design a restricted expression grammar then.
- Supply chain: pin versions via the snapshot; review upgrades; install only from the package index.
- No secrets, tokens or credentials in the repository; the repository remains private [C].

---

## 14. Future browser architecture [F]

Not part of any immediate deliverable [C]. The architecture keeps the option open at no cost *if* these preconditions hold, which the first release already requires:

| Precondition | How the current design satisfies it |
|---|---|
| Core importable without Qt | AP-2 and the import-boundary test. |
| Configurations and results serialisable | Plain data + units + JSON (§9). |
| No hidden global state | AP-9. |

```mermaid
flowchart LR
    subgraph Now["First release"]
        D["PySide6 desktop"] --> K["core + laboratories"]
    end
    subgraph Later["Possible future (not committed)"]
        W["Browser UI"] --> A["API layer\n(e.g. FastAPI)"]
        A --> K2["same core + laboratories"]
        W -.->|alternative| P["In-browser Python runtime"]
    end
```

Options to evaluate later: (A) Python web API + browser front-end; (B) client-side Python runtime in the browser. Trade-offs (latency, hosting, security of user models, packaging scientific libraries) are an open evaluation, not a decision.

---

## 15. Architectural decisions and trade-offs

| ADR | Decision | Status | Trade-off / alternatives |
|---|---|---|---|
| ADR-001 | Python 3.14, standard GIL-enabled build; no silent move to 3.15. | **C** | Newer runtime may lag some wheels; stability favoured over novelty. |
| ADR-002 | `core/` and `laboratories/` are Qt-free; interface is a thin client. | **C** | Slightly more indirection; enables headless tests and a future web UI. |
| ADR-003 | SI floats in numerical kernels; Pint at boundaries. | P | Less compile-time unit safety inside kernels; compensated by boundary checks and tests. |
| ADR-004 | Single constants provider with provenance (CODATA 2022). | P / Q | Own transcription is traceable but laborious; `scipy.constants` is convenient but edition must be verified. |
| ADR-005 | `solve_ivp` for general IVPs; custom symplectic integrator for long-term gravitation. | P | Custom code needs its own validation; SciPy has no symplectic solvers. |
| ADR-006 | File-based persistence (JSON); no database. | **C** (no DB) / P (JSON) | Limited querying; adequate for first release and diff-friendly. |
| ADR-007 | PyQtGraph for interactive, Matplotlib for static output. | P | Two plotting libraries; mitigated by thin plot functions over one `Result`. |
| ADR-008 | Lightweight lab contract + registry; no plug-in framework. | P | Less flexible than entry-point plug-ins; sufficient for five in-repo labs. |
| ADR-009 | SymPy derives equations at development time; the runtime uses NumPy-callable forms. | **Q** | Run-time SymPy gives flexibility for the future sandbox but costs start-up time and ties computation to symbolic caches. |
| ADR-010 | Package layout: current top-level `core/`, `laboratories/`, `interface/` **vs** a single `labbench` package with `pyproject.toml`. | **Q** (OQ-017) | Generic top-level names (`core`, `interface`) can collide on `sys.path` and complicate packaging; changing later is a mechanical but wide refactor. Decide before M1 imports spread. |
| ADR-011 | Compute off the GUI thread for long runs. | **Q** (OQ-011) | Threading complexity vs responsiveness. |
| ADR-012 | Extract-on-second-use for shared code. | P | Temporary duplication between the first two labs; avoids premature abstraction. |

---

## 16. Licensing considerations

*Not legal advice; review before any distribution.*

- **LabBench original code: MIT** [C]; copyright notice currently names BholaSoham.
- **Third-party dependencies keep their own licences.** Do not state that all dependencies are MIT.
- **PySide6 (Qt for Python)** is offered under LGPL/GPL/commercial terms. Running or sharing *source* that imports PySide6 differs from *distributing a bundled application* (e.g. via PyInstaller), where LGPL obligations (notices, ability to replace Qt libraries, licence texts) must be satisfied or a commercial licence considered. Decision deferred to OQ-018.
- Other dependencies' licence terms are believed to be permissive (BSD-style, MIT, or PSF-style for Matplotlib), but this must be **verified from each installed package's own metadata**, not assumed from this document.
- Maintain a `THIRD_PARTY_NOTICES`-style record (generated from package metadata) and a bibliography that records each reference's licence (e.g. textbook/open-course licence terms) per SCI-015.
- Constants and published reference data may have attribution requirements; record provenance.

---

## 17. Future extension points

| Extension | Where it plugs in | Precondition |
|---|---|---|
| New laboratory | New `laboratories/<lab>/` implementing the lab contract + model card + tests | Passes Definition of Done ([Plan.md §15](Plan.md)). |
| New integrator | `core/` numerical methods with convergence tests | Documented rationale (SCI-004). |
| Custom models (sandbox) | A model-definition layer over the lab contract | Safe expression handling; validity-domain and validation story for user models. |
| Experiment comparison | Run-record store + comparison views (R2) | Stable run-record schema. |
| Persistence upgrade | Replace/augment file store behind the record interface (stdlib SQLite first) | Demonstrated need. |
| Additional units/systems | Pint registry configuration | SI remains canonical internally. |
| Browser front-end | API layer over `core` | §14 preconditions. |
| CI | GitHub Actions running pytest (offscreen Qt) | Repository plan/cost and OQ decisions. |

---

## 18. Proposed layout (existing directories preserved)

```
LabBench/
├── core/            # shared scientific infrastructure (create modules on demand)
├── laboratories/    # one package per lab
├── interface/       # PySide6 application
├── tests/           # mirrors the above; markers per §11
├── docs/            # PRD.md, Architecture.md, Setup.md, Plan.md,
│                    #   laboratories/<lab>.md (model cards), references (bibliography)
├── main.py          # application entry point (not yet implemented)
├── requirements.in  # eight approved top-level dependencies (existing)
├── requirements.txt # exact snapshot — to be generated (Setup.md §9)
├── README.md        # to be written
└── LICENSE          # MIT (existing)
```
`pyproject.toml` is **not** assumed to exist; whether to add one is tied to ADR-010. No directory above is claimed to contain implementation yet.
