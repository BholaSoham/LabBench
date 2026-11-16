# LabBench — Product Requirements Document (PRD)

**An Interactive Computational Physics Laboratory**
*Experiment. Simulate. Understand.*

| Field | Value |
|---|---|
| Document | `PRD.md` |
| Version | 0.1.0-draft |
| Date | 15 November 2026 |
| Status | Draft for owner review |
| Owner | Project owner (GitHub: BholaSoham) |
| Related documents | [Architecture.md](Architecture.md) · [Setup.md](Setup.md) · [Plan.md](Plan.md) |

### Labelling convention (used in all four documents)

| Label | Meaning |
|---|---|
| **[C]** | **Confirmed** — stated by the owner in the master prompt or the additional specification. |
| **[P]** | **Proposed** — drafted here to make a decision concrete; needs owner approval. |
| **[F]** | **Future possibility** — not a commitment for the first release. |
| **[Q]** | **Open question** — unresolved; see [§17](#17-open-questions). |

Priority tags: **R1** = first release; **R2** = after the first release; **P001** = needed by Prototype 001 ([Plan.md](Plan.md) M1).

### Honest status of the project (15 November 2026)

- The development environment exists and all eight approved dependencies **import successfully**. That is the *only* verification performed.
- The repository skeleton exists (`core/`, `docs/`, `interface/`, `laboratories/`, `tests/`, `main.py`); the directories are mostly empty.
- **No simulation, GUI, numerical validation or scientific test has been implemented or run.** Nothing in this document should be read as a claim that any functionality exists.

---

## Table of contents

1. [Executive summary](#1-executive-summary)
2. [Product vision](#2-product-vision)
3. [Problem statement](#3-problem-statement)
4. [Objectives](#4-objectives)
5. [Target audience and personas](#5-target-audience-and-personas)
6. [User needs and use cases](#6-user-needs-and-use-cases)
7. [Operating modes](#7-operating-modes)
8. [Functional requirements](#8-functional-requirements)
9. [Scientific accuracy requirements](#9-scientific-accuracy-requirements)
10. [Non-functional requirements](#10-non-functional-requirements)
11. [Reproducibility requirements](#11-reproducibility-requirements)
12. [Accessibility and usability](#12-accessibility-and-usability)
13. [First-release scope and out-of-scope items](#13-first-release-scope-and-out-of-scope-items)
14. [Long-term roadmap](#14-long-term-roadmap)
15. [Success criteria](#15-success-criteria)
16. [Risks and constraints](#16-risks-and-constraints)
17. [Open questions](#17-open-questions)
- [Appendix A — Source reconciliation register](#appendix-a--source-reconciliation-register)
- [Appendix B — Glossary](#appendix-b--glossary)

---

## 1. Executive summary

LabBench is an open-source, desktop-first computational physics laboratory. Users select a physical phenomenon, manipulate its parameters and initial conditions, run a mathematical model, and inspect the result through interactive visualisations — with every assumption, approximation, numerical method and limitation disclosed rather than hidden.

The first release targets **five confirmed laboratories**: Projectile Motion, Pendulum and Oscillations, Gravitational Systems, Waves, and Electric Fields. Two operating modes — **Explore** (interactive) and **Experiment** (structured, reproducible) — sit on top of a **single shared scientific core**, so physics is implemented once and never duplicated per interface.

The product's defining commitment is **scientific accuracy**. A simulation that looks convincing but cannot be traced to documented equations, a justified numerical method and validation tests is considered a defect, not a feature.

The approved stack is Python 3.14 with NumPy, SciPy, SymPy, Pint, Matplotlib, PyQtGraph, PySide6 and pytest. The browser interface and any database are deferred.

---

## 2. Product vision

### 2.1 Identity [C]

| Item | Value |
|---|---|
| Name | LabBench |
| Subtitle | An Interactive Computational Physics Laboratory |
| Tagline | *Experiment. Simulate. Understand.* |

(See [D-01, D-02](#appendix-a--source-reconciliation-register) for how this was reconciled with the master prompt.)

### 2.2 Mission [C]

Build an open-source computational physics laboratory that allows students, enthusiasts and curious minds to explore physical phenomena through interactive simulations, mathematical modelling and visual experimentation — bridging theoretical physics and computational experimentation, and serving researchers as an important advanced-user group.

### 2.3 Three layers of the vision [C]

| Layer | Description | Release horizon |
|---|---|---|
| 1. General Physics Laboratory | A collection of experiments. | **R1:** the five confirmed labs. Optics and other domains are [F]. |
| 2. Computational Physics Engine | Mathematical models, numerical methods, variable manipulation, simulation engines. | **R1:** the shared core underlying all five labs. |
| 3. Advanced Scientific Sandbox | Users create, modify and experiment with their own physical systems. | [F] — long-term; not an R1 commitment. |

### 2.4 First-release principles [C]

Visual quality · Interactive simulations · Scientific accuracy · Mathematical depth · Reproducible experiments · Open-source extensibility.

**Precedence rule [C]:** these are listed unordered, **except** that scientific accuracy overrides all others. Visual appeal never justifies an inaccurate, undisclosed or misleading representation (SCI-017).

---

## 3. Problem statement

*(Proposed framing [P].)*

Physics is taught through equations, but understanding often requires *running* them: changing a parameter, watching behaviour change, and checking the result against theory. Many visual simulations present plausible-looking output without exposing their governing equations, approximations or numerical error, so the viewer cannot tell a faithful model from a convincing animation. Research-grade numerical code, conversely, is rarely designed for interactive exploration or for learners.

LabBench addresses this gap: an environment in which every simulation is **interactive**, **transparent** (equations, units, assumptions and limitations visible), **validated** (against analytical solutions, conservation laws and trusted references) and **reproducible** (any experiment can be saved and re-run).

---

## 4. Objectives

| ID | Objective | Label |
|---|---|---|
| OBJ-1 | Deliver five physically correct, documented laboratories sharing one reusable core. | C |
| OBJ-2 | Make scientific accuracy verifiable: every model carries governing equations, disclosed assumptions, a justified numerical method and validation tests. | C |
| OBJ-3 | Provide Explore Mode (interactive) and Experiment Mode (structured, reproducible) over identical scientific code. | C |
| OBJ-4 | Let users compare numerical results with analytical solutions and trusted reference data. | C |
| OBJ-5 | Establish a clean, documented, MIT-licensed repository suitable for eventual open-source contribution. | C |
| OBJ-6 | Keep the architecture lean and extensible, deferring sandbox/custom-model ambitions until the foundation is validated. | C |
| OBJ-7 | Demonstrate a credible, honestly-scoped snapshot at the Code in Place X deadline (30 November 2026, 4:29 PM IST). | C (deadline) / P (scope) |

---

## 5. Target audience and personas

### 5.1 Audience [C, reconciled — see D-03]

- **Primary (broad):** students, physics enthusiasts and curious minds.
- **Included:** undergraduate and postgraduate students; independent learners; aspiring computational scientists.
- **Important advanced-user group:** researchers and individuals interested in computational physics and scientific experimentation. LabBench must remain *trustworthy enough for them* (traceable models, disclosed numerical error) without becoming *inaccessible to everyone else*.

### 5.2 Personas [P]

*Illustrative archetypes for design decisions; not derived from user research.*

| Persona | Goal | What LabBench must give them |
|---|---|---|
| **Undergraduate Student** | Build intuition for mechanics, waves, electrostatics; check homework-style results. | Immediate interaction, visible equations, clear units, comparison with the analytical result. |
| **Independent Learner / Enthusiast** | Explore "what happens if…" without a formal course. | Gentle defaults, plain-language physical interpretation, no hidden assumptions. |
| **Aspiring Computational Scientist** | Learn numerical methods; see solver behaviour, energy drift, convergence. | Selectable methods, tolerance disclosure, diagnostics, reproducible runs. |
| **Researcher / Advanced User** | Probe nonlinear and chaotic behaviour; cross-check numerical output. | Documented models and references, exact configuration capture, validation status, exportable data. |
| **Contributor (future)** | Add or maintain a laboratory. | Modular lab structure, a clear lab contract, model-card and test conventions. |

---

## 6. User needs and use cases

| ID | Use case | Mode | Lab(s) | Label |
|---|---|---|---|---|
| UC-01 | Change launch angle/speed and watch the trajectory, range and peak height update. | Explore | Projectile | C |
| UC-02 | Compare ideal vs drag-affected flight and see how range changes. | Explore | Projectile | P |
| UC-03 | Compare small-angle and exact pendulum motion at growing amplitude. | Explore | Pendulum | C |
| UC-04 | Observe sensitivity of a double pendulum to initial conditions. | Explore | Pendulum | C (eventual) |
| UC-05 | Set up a two-body orbit and watch energy/momentum diagnostics. | Explore/Experiment | Gravitational | C |
| UC-06 | Compare an integrator's energy drift over many orbits. | Experiment | Gravitational | C |
| UC-07 | Superpose two waves and observe constructive/destructive interference. | Explore | Waves | C |
| UC-08 | Place charges and view field vectors, potential, field lines, equipotentials. | Explore | Electric | C |
| UC-09 | Save a configuration, close the app, re-open and reproduce the same result. | Experiment | All | C |
| UC-10 | Read what physics a model implements, what it ignores, and how it was validated. | Both | All | C |
| UC-11 | Compare two saved experiment configurations side by side. | Experiment | All | C (eventual, R2) |

---

## 7. Operating modes

**Hard rule [C]:** both modes use the **same scientific models and computational implementations**. No physics calculation may be duplicated in an interface layer (FR-006; see [Architecture.md §5](Architecture.md)).

### 7.1 Explore Mode [C]

Interactive exploration: select a phenomenon, manipulate parameters, observe behaviour change, explore visual representations, understand the mathematical relationships.

| Aspect | Requirement |
|---|---|
| State | Ephemeral; no persistence required. |
| Feedback | Rapid re-run/redraw on parameter change; light diagnostics. |
| Disclosure | Equations, assumptions, units and limitations remain visible (FR-007, FR-009). |

### 7.2 Experiment Mode [C]

Structured experimentation: configure experiments, define initial conditions, select models, execute, analyse numerical outputs, compare configurations, examine graphs and physical quantities, save and reproduce.

| Capability | Label | Priority |
|---|---|---|
| Configure experiment (model, parameters, initial conditions, solver settings) | C | R1 |
| Execute and view graphs, quantities and diagnostics | C | R1 |
| Save and re-load a configuration and reproduce the run | C | R1 (minimal) |
| Compare numerical output with analytical/reference solution | C | R1 where a reference exists |
| Compare multiple experiment configurations | C ("eventually") | R2 |
| Custom models / user-defined systems | C (long-term vision) | F |

---

## 8. Functional requirements

Requirement IDs are grouped by range: FR-001–099 platform and cross-cutting; FR-1xx Projectile; FR-2xx Pendulum; FR-3xx Gravitational; FR-4xx Waves; FR-5xx Electric. Equations in this section are a **proposed scientific starting point and are unverified**: each must be checked against its cited reference and recorded in the lab's model card *before* implementation (SCI-009).

### 8.1 Platform and cross-cutting

| ID | Requirement | Label | Priority |
|---|---|---|---|
| FR-001 | Desktop application built with PySide6; macOS is the development and primary target platform. Other OSs untested ([Q] OQ-010). | C / P | R1 |
| FR-002 | A home view lists the five laboratories and launches each in Explore Mode. | P | R1 |
| FR-003 | Every laboratory exposes each parameter with **name, symbol, unit, valid range and default**. | C (SIP-2) | R1 |
| FR-004 | Explore Mode as specified in §7.1. | C | R1 |
| FR-005 | Experiment Mode as specified in §7.2 (minimal subset in R1). | C | R1 (min) / R2 |
| FR-006 | Both modes call one shared scientific core; no physics in `interface/`. | C | R1 |
| FR-007 | Each laboratory shows a *Physics panel*: governing equations, assumptions/approximations, physical interpretation of each visualisation, limitations, references. | C | R1 |
| FR-008 | All displayed quantities and axes carry units; internal units are SI. | C | R1 |
| FR-009 | Every result discloses the numerical method, solver settings and relevant numerical-accuracy indicators (e.g. energy error). | C (SIP-6) | R1 |
| FR-010 | A *validation status* indicator shows which validation layers exist for the active model; models without validation tests are labelled **"Unvalidated"**. | P | R1 |
| FR-011 | Save an experiment configuration to a human-readable file and re-load/re-run it (format: [Q] OQ-008). | C / P | R1 |
| FR-012 | Export plots as images. | P | R1 |
| FR-013 | Export numerical results (arrays with units and metadata). No pandas dependency ([Architecture.md §9](Architecture.md)). | P | R2 |
| FR-014 | Overlay/compare multiple experiment runs. | C (eventual) | R2 |
| FR-015 | Show numerical vs analytical/reference comparison (error plot/summary) wherever a reference exists. | C | R1 (projectile ideal at minimum) |
| FR-016 | Input validation with explicit, specific messages; **no silent clamping or correction** of user input. | P (from SCI-016) | R1 |
| FR-017 | Reset a laboratory to documented defaults. | P | R1 |
| FR-018 | Custom user-defined physical models. | F | — |
| FR-019 | Browser-based interface. | F (deferred) | — |

### 8.2 Projectile Motion Laboratory

**Scientific basis (unverified draft).** Ideal: constant acceleration −g along y. With launch speed v₀, angle θ, launch height y₀: x(t) = x₀ + v₀cosθ·t; y(t) = y₀ + v₀sinθ·t − ½gt². For y₀ = 0: H = (v₀sinθ)²/2g, T = 2v₀sinθ/g, R = v₀²sin2θ/g.
Drag: linear, m·dv/dt = m·**g** − b·**v**; quadratic, m·dv/dt = m·**g** − ½ρC_dA|**v**|**v**. Linear drag has a closed-form solution (exponential approach to terminal velocity) usable as an independent reference; full 2D quadratic drag has none and relies on numerical validation (convergence, limiting cases, energy dissipation).

| ID | Requirement | Label | Priority |
|---|---|---|---|
| FR-101 | Initial speed input. | C | R1, P001 |
| FR-102 | Launch angle input. | C | R1, P001 |
| FR-103 | Variable gravitational acceleration (user-entered). Body presets only from an approved source ([Q] OQ-006). | C / Q | R1 |
| FR-104 | Ideal projectile motion (no drag), with closed-form solution. | C | R1, P001 |
| FR-105 | Motion with air resistance, clearly distinguished from ideal motion. | C | R1 |
| FR-106 | Linear and quadratic drag models. | P (master: "potentially") | R1 |
| FR-107 | Drag parameters exposed with units where applicable: air density ρ, drag coefficient C_d, reference area A, mass m (and linear coefficient b). | C | R1 |
| FR-108 | Initial launch height y₀. | P | R1 |
| FR-109 | Trajectory visualisation. | C | R1, P001 |
| FR-110 | Horizontal and vertical velocity components vs time. | C | R1 |
| FR-111 | Output maximum height, flight time and horizontal range; with drag these are computed numerically (event detection), not by ideal formulas. | C / P | R1 |
| FR-112 | Overlay ideal and drag trajectories. | P | R1 |
| FR-113 | Numerical-vs-analytical comparison panel for ideal motion. | C | R1, P001 |
| FR-114 | Termination criterion (ground impact at documented ground level) documented and shown. | P | R1 |

### 8.3 Pendulum and Oscillations Laboratory

**Scientific basis (unverified draft).** Simple pendulum: θ̈ = −(g/L)sinθ (exact nonlinear); small-angle: θ̈ = −(g/L)θ, ω₀ = √(g/L). Exact period T = 4√(L/g)·K(sin(θ₀/2)) with K the complete elliptic integral of the first kind (an independent reference computable with SciPy; mind SciPy's parameter convention m = k²). Double pendulum (angles from the downward vertical): T = ½(m₁+m₂)L₁²θ̇₁² + ½m₂L₂²θ̇₂² + m₂L₁L₂θ̇₁θ̇₂cos(θ₁−θ₂); V = −(m₁+m₂)gL₁cosθ₁ − m₂gL₂cosθ₂; equations of motion from the Euler–Lagrange equations, derived symbolically with SymPy and cross-checked.

| ID | Requirement | Label | Priority |
|---|---|---|---|
| FR-201 | Simple pendulum, exact nonlinear model. | C | R1 |
| FR-202 | Small-angle (linear) model, selectable and labelled as an approximation; the app shows where it stops being adequate. | C | R1 |
| FR-203 | Double pendulum via coupled equations of motion. | C | R1 |
| FR-204 | Inputs: L, m, g, initial angle(s) and angular velocity(ies) (double: L₁, L₂, m₁, m₂, θ₁, θ₂, θ̇₁, θ̇₂). | C / P | R1 |
| FR-205 | Angular displacement vs time; oscillatory motion view. | C | R1 |
| FR-206 | Phase-space plot. | P | R1 |
| FR-207 | Kinetic, potential and total energy vs time; energy-error indicator for undamped systems. | C | R1 |
| FR-208 | Period measurement compared against small-angle and exact (elliptic-integral) references. | P | R1 |
| FR-209 | Symbolic derivation of the double-pendulum equations with SymPy, documented in the model card. | C | R1 |
| FR-210 | Document the potential-energy zero-level convention. | P | R1 |
| FR-211 | Chaotic-behaviour demonstrations (e.g. divergence of nearby initial conditions; Lyapunov-type analysis). | C ("eventually") | R2 |
| FR-212 | Damping/driving. | F | — |

### 8.4 Gravitational Systems Laboratory

**Scientific basis (unverified draft).** Newtonian gravity: **a**ᵢ = G Σ_{j≠i} mⱼ(**r**ⱼ−**r**ᵢ)/|**r**ⱼ−**r**ᵢ|³. Total energy E = Σ½mᵢvᵢ² − G Σ_{i<j}mᵢmⱼ/|**r**ᵢⱼ|; total momentum and angular momentum are conserved for the isolated system. Two-body reference: Kepler's laws, T = 2π√(a³/G(M+m)), orbital energy relations, and Kepler's equation for analytic positions. G is taken from the CODATA 2022 dataset with its uncertainty recorded (SCI-011).

| ID | Requirement | Label | Priority |
|---|---|---|---|
| FR-301 | Two-body Newtonian gravitational interaction. | C | R1 |
| FR-302 | Planetary orbital simulation with user-configurable masses, positions and velocities. Real solar-system presets only from a sourced dataset ([Q] OQ-006). | C / Q | R1 |
| FR-303 | Multiple-body (N ≥ 3) interaction; maximum N decided from Prototype benchmarks ([Q] OQ-013). | C | R1 (may follow two-body) |
| FR-304 | Orbital trajectory visualisation. | C | R1 |
| FR-305 | Monitor total energy and linear momentum; angular momentum as an additional invariant. | C / P | R1 |
| FR-306 | Selectable integration method including at least one general-purpose method and one symplectic method. | C ("investigate") / P | R1 |
| FR-307 | Display numerical energy drift over time, per method. | C | R1 |
| FR-308 | Optional centre-of-mass frame. | P | R1 |
| FR-309 | Close-encounter policy: warn the user; **no silent softening or step manipulation**. Any softening is an explicit, disclosed option. | P | R1 |
| FR-310 | Validation against the Kepler two-body problem and other suitable reference cases ([Q] OQ-014 for source). | C | R1 |
| FR-311 | Relativistic corrections, non-point masses, perturbations. | F | — |

### 8.5 Wave Laboratory

**Scientific basis (unverified draft; wave model is [Q] OQ-004).** Proposed first model: the 1-D linear, non-dispersive wave equation ∂²u/∂t² = v²∂²u/∂x² (ideal string as the concrete medium). Travelling wave u = A sin(kx − ωt + φ) with v = fλ = ω/k. Superposition holds *because* the model is linear. Standing wave from equal counter-propagating waves: u = 2A sin(kx)cos(ωt). Bounded string with fixed ends: fₙ = nv/2L.
**Scientific caveat:** in a given medium v is fixed, so frequency and wavelength are *not independent*. The UI must make explicit what changes when the user varies f or λ (OQ-004).

| ID | Requirement | Label | Priority |
|---|---|---|---|
| FR-401 | Travelling waves. | C | R1 |
| FR-402 | Amplitude, frequency and wavelength manipulation, with wave speed derived/visualised consistently with the chosen model. | C | R1 |
| FR-403 | Wave superposition (linear model only; non-linear behaviour not offered under this model). | C | R1 |
| FR-404 | Constructive and destructive interference demonstrable via phase difference. | C | R1 |
| FR-405 | Standing waves (counter-propagating superposition; bounded-medium modes). | C | R1 |
| FR-406 | Wave-speed visualisation (e.g. a marked phase point advancing at v). | C | R1 |
| FR-407 | Document the medium, wave type, governing equation and boundary conditions in use. | C | R1 |
| FR-408 | Time animation with play/pause/scrub; animation time-scaling disclosed. | P | R1 |
| FR-409 | Phase and phase-difference inputs. | P | R1 |
| FR-410 | Dispersion, damping, non-linear waves, 2-D/3-D waves, optics. | F | — |

### 8.6 Electric Field Laboratory

**Scientific basis (unverified draft).** Coulomb field **E**(**r**) = (1/4πε₀) Σ qᵢ(**r**−**r**ᵢ)/|**r**−**r**ᵢ|³; potential V(**r**) = (1/4πε₀) Σ qᵢ/|**r**−**r**ᵢ| (zero at infinity); force **F** = q**E**; **E** = −∇V. Field and potential are different physical quantities and are never conflated in the UI. ε₀ is taken from CODATA 2022 (it is a measured quantity since the 2019 SI revision, not an exact constant — to be confirmed against the dataset).

| ID | Requirement | Label | Priority |
|---|---|---|---|
| FR-501 | Single point charge. | C | R1 |
| FR-502 | Multiple point charges; maximum count decided later ([Q] OQ-013). | C | R1 |
| FR-503 | Manipulate charge magnitude and sign; position manipulation. | C / P | R1 |
| FR-504 | Electric-field vector visualisation. | C | R1 |
| FR-505 | Electric potential visualisation. | C | R1 |
| FR-506 | Electric field-line visualisation. | C | R1 |
| FR-507 | Equipotentials. First release renders them as **contours on a plane**; true 3-D equipotential surfaces are [F] (see OQ-005). | C / Q | R1 |
| FR-508 | Force on a test charge (**F** = q**E**). | C (specification) | R1 |
| FR-509 | Point-charge singularity policy: values are undefined at a charge's location; a documented exclusion/mask region is applied and **disclosed**, never silently clamped. | C | R1 |
| FR-510 | Charge polarity handled throughout (field direction, line start/end, potential sign). | C | R1 |
| FR-511 | Probe readout of **E** and V at a chosen point. | P | R1 |
| FR-512 | Document the physical interpretation and limits of each visual (e.g. line density in a planar slice of a 3-D field is not quantitatively proportional to |**E**|). | C | R1 |
| FR-513 | Conductors, dielectrics, continuous charge distributions, time-varying fields. | F | — |

---

## 9. Scientific accuracy requirements

**SCIENTIFIC ACCURACY IS NON-NEGOTIABLE [C].** No fabricated data, hidden assumptions, unexplained approximations, unverified equations, unsupported claims, arbitrary physical constants or misleading visualisations.

### 9.1 Scientific Integrity Protocol (authoritative; from the additional specification) [C]

| ID | Requirement |
|---|---|
| SCI-001 | Every model has a **documented governing equation**. |
| SCI-002 | Every parameter has a defined physical meaning, symbol, **unit** and valid range. |
| SCI-003 | Every approximation is **explicitly disclosed** (and justified). |
| SCI-004 | Every numerical method has a **documented rationale**. |
| SCI-005 | Every simulation has **validation tests**. |
| SCI-006 | Every result discloses relevant **limitations and numerical accuracy**. |
| SCI-007 | **No fabricated** scientific data or unsupported claims — including invented citations, DOIs, benchmark results or accuracy guarantees. |

### 9.2 Additional requirements carried over from the master prompt and design decisions

| ID | Requirement | Label |
|---|---|---|
| SCI-008 | Initial conditions are explicit, recorded with every run, and never implied. | C |
| SCI-009 | Each model has a **model card** (in `docs/`, see [Architecture.md §6](Architecture.md)) containing: governing equations; parameters/units/ranges; initial conditions; assumptions and approximations; numerical method and rationale; error considerations; validation tests (by ID) and their status; references; limitations; model version. Equations are verified against the cited reference *before* implementation. | C / P |
| SCI-010 | Four validation layers per laboratory (eventually): **mathematical**, **numerical**, **physical**, **visual** (§9.3). | C |
| SCI-011 | **Constants provenance:** the initial reference dataset is the **NIST 2022 CODATA** edition. Every constant records name, symbol, value, standard uncertainty, unit, exact/measured flag, edition, source URL and transcription/retrieval date. | C |
| SCI-012 | **Single source of truth** for constants and unit definitions; no literal constants scattered in code ([Q] OQ-007 on provider). | P |
| SCI-013 | SI is the default unit system; dimensional consistency is checked at input/output boundaries. Other unit systems are [F]. | C |
| SCI-014 | Solver tolerances are **not** evidence of physical accuracy. Model validity is established separately; convergence studies are required before any accuracy statement is made. | C |
| SCI-015 | Maintain a bibliography of references with: source class (peer-reviewed / preprint / educational / library documentation / dataset), exact title, edition/version, URL, licence information, and the models each supports. Prefer the hierarchy: NIST/CODATA → university textbooks → peer-reviewed papers → MIT OCW and similar → library documentation → published experimental datasets. | C |
| SCI-016 | No arbitrary scaling factors (e.g. "slowing-down" fudge for drag) and no parameter tuned for visual appeal. | C |
| SCI-017 | Visualisations render **only** data computed by the core: no undisclosed smoothing, interpolation, clamping or rescaling; axes are labelled with units; masks (e.g. singularity regions) are disclosed. | C |
| SCI-018 | Models state their **validity domain**; the app warns when parameters leave it (e.g. drag model outside its regime). | P |
| SCI-019 | Validation-test tolerances are justified in the test or model card, not tuned until tests pass. | P |
| SCI-020 | Source classification must distinguish MIT-authored research, MIT OpenCourseWare materials and MIT-hosted repositories; they are not interchangeable authorities. | C |
| SCI-021 | Validation tests must include **independent** references (closed-form results, conservation laws, library special functions, published worked values) — not only code checked against a re-implementation of itself. | P |
| SCI-022 | No document or UI element may claim validation that has not been run. | C |

### 9.3 The four validation layers [C]

| Layer | Purpose | Initial examples (all *planned*, none yet implemented) |
|---|---|---|
| Mathematical | Verify equations, derivations, relationships. | Symbolic-vs-hand derivation of double-pendulum EOM; units of every term; limiting forms. |
| Numerical | Solver behaviour, convergence, tolerances. | Error shrinks as tolerance tightens; method-order checks; step-size studies. |
| Physical | Conservation laws and known results. | Energy (ideal pendulum), energy/momentum/angular momentum (N-body), Kepler's laws, Coulomb scaling. |
| Visual | Plots faithfully represent computed data. | Plotted arrays equal `Result` arrays; correct axes and units; mask disclosure. |

Lab-specific starting points (from the master prompt, [C]): projectile — analytical comparison, zero-gravity limit, launch-angle symmetries, tolerance convergence; pendulum — undamped energy conservation, small-angle agreement; gravitational — energy and momentum monitoring, long-term drift; waves — superposition and wave-relationship checks; electrostatics — Coulomb's law, vector superposition, potential.

---

## 10. Non-functional requirements

Quantitative targets are deliberately **not invented**. They are set from Prototype 001 measurements ([Plan.md](Plan.md) M1, OQ-012).

| ID | Category | Requirement | Label |
|---|---|---|---|
| NFR-001 | Architecture | Scientific computation is separate from UI logic; `core/` and `laboratories/` import no Qt. | C |
| NFR-002 | Modularity | Each laboratory is independently maintainable and testable headlessly. | C |
| NFR-003 | Reuse | Common numerical/units/validation functionality lives in a shared core; shared code is extracted when a second lab needs it. | C / P |
| NFR-004 | Leanness | No unnecessary files, abstractions or dependencies; optional dependencies (pandas, SQLAlchemy, SQLite/PostgreSQL, FastAPI, PyInstaller) require a demonstrated need. | C |
| NFR-005 | Performance | Explore Mode remains responsive during parameter changes; heavy runs must not freeze the GUI (threading policy [Q] OQ-011). Targets set after Prototype 001 benchmarks. | P |
| NFR-006 | Reliability | Solver failures, non-finite values and invalid input produce explicit, user-visible errors/warnings — never silent wrong output. | P |
| NFR-007 | Testability | All scientific code is runnable and testable without a GUI (pytest). | C |
| NFR-008 | Portability | Primary target macOS; Python 3.14 GIL-enabled; no use of the free-threaded build and no silent move to 3.15. | C |
| NFR-009 | Licensing | Original code MIT; third-party dependencies keep their own licences; third-party notices maintained; PySide6 licensing reviewed before any distribution. | C |
| NFR-010 | Documentation | Every laboratory has a model card; README, Setup, Architecture and Plan are kept in sync. | C |
| NFR-011 | Security | Experiment files are untrusted input: parsed with a safe format, validated, never executed (no pickle, no `eval`). | P |
| NFR-012 | Maintainability | Clear naming, type hints encouraged, consistent formatting/linting (tooling [Q]; not added to the eight approved dependencies without approval). | P |

---

## 11. Reproducibility requirements

| ID | Requirement | Label |
|---|---|---|
| NFR-101 | An experiment configuration fully determines a run: no hidden state or implicit defaults at run time. | C |
| NFR-102 | The configuration records: laboratory and model identifier and version, all parameters with units, initial conditions, solver method and tolerances/step size, display-independent settings, and a schema version. | P |
| NFR-103 | The run record additionally stores environment provenance: LabBench version/commit, Python version, versions of NumPy/SciPy/SymPy/Pint, and the constants dataset edition. | P |
| NFR-104 | Saved experiments are human-readable and diff-friendly (format [Q] OQ-008). | P |
| NFR-105 | Any stochastic feature must take an explicit recorded seed. (None are planned.) | P |
| NFR-106 | Re-running on the same environment is expected to give identical results. **Bitwise identity across platforms/library versions is not guaranteed**; reproduction is judged within documented tolerances. | P |
| NFR-107 | Chaotic systems (double pendulum, N-body) are documented as numerically sensitive: reproducibility holds for identical configuration and environment, not for perturbed ones. | P |

---

## 12. Accessibility and usability

These are design targets [P], not claims of conformance.

| ID | Requirement |
|---|---|
| NFR-201 | Full keyboard operation of parameter controls and mode switching. |
| NFR-202 | Information is never conveyed by colour alone (field sign, trajectories, energies); colour-vision-safe palettes. |
| NFR-203 | Adequate text/background contrast; user-adjustable font size where Qt allows. |
| NFR-204 | Every graph has a numerical/text equivalent (values panel or table) and labelled units. |
| NFR-205 | Plain-language physical interpretation accompanies each equation (supports non-expert users). |
| NFR-206 | Progressive disclosure: simple defaults for learners; diagnostics and solver settings available to advanced users. |
| NFR-207 | Sensible defaults for every parameter, each with documented provenance. |

---

## 13. First-release scope and out-of-scope items

### 13.1 In scope (R1) [C unless noted]

- All **five laboratories** at the capability level tagged R1 in §8.
- Explore Mode for every laboratory; Experiment Mode minimal subset (configure, run, save/load, reproduce).
- Shared core: units (Pint), constants (CODATA 2022), numerical solvers, validation helpers.
- Per-lab model cards, validation tests, bibliography, README, licensing notices.
- Desktop application (PySide6; PyQtGraph interactive plots; Matplotlib static plots/exports).

> **Scope note [P]:** all five labs remain confirmed first-release requirements. The Code in Place X deadline (30 Nov 2026) is a *milestone on the path to* the first release, not necessarily its end; what is demonstrated on 30 November is a **submission snapshot** described honestly in the README. See [Plan.md §13](Plan.md) and OQ-003.

### 13.2 Explicitly out of scope for the first release

| Item | Status |
|---|---|
| Browser interface / web backend | Deferred [C] |
| Any database (SQLite, PostgreSQL, SQLAlchemy) | Not required [C] |
| pandas | Not added without demonstrated need [C] |
| Tkinter | Not introduced [C] |
| Custom physical models; Advanced Scientific Sandbox | [F] |
| Optics, quantum physics, electromagnetism beyond electrostatic point charges, advanced classical mechanics (rigid bodies, continuum) | [F] |
| Multi-system interconnection | [F] |
| Additional unit systems | [F] |
| Wind, Magnus effect, altitude-dependent ρ or g, Earth rotation/curvature (projectile) | Out of model; disclosed as limitations |
| Relativistic/perturbative gravity; non-point masses | Out of model |
| Dispersive/damped/non-linear waves; 2-D/3-D wave fields | Out of model |
| Conductors, dielectrics, continuous charge distributions, magnetostatics | Out of model |
| Public repository release | **Not during initial development** [C] |
| Distribution packaging (PyInstaller) | Deferred; requires PySide6 licence review |
| Performance guarantees, accuracy guarantees | Not offered (SCI-007) |

---

## 14. Long-term roadmap

All items below are **[F]**, not commitments. Phases and dates for committed work are in [Plan.md](Plan.md).

| Horizon | Possibilities |
|---|---|
| After R1 | Multi-run comparison; richer analysis tools; damping/driving; chaos diagnostics; extended presets from sourced data. |
| Mid-term | Optics; wider electromagnetism; additional classical mechanics; dispersive waves; CI and packaged desktop builds (after licence review). |
| Long-term | Custom physical systems and user-defined models (with safe expression handling); interconnected systems; quantum models; research-oriented experimentation and analysis; browser interface reusing the same core ([Architecture.md §14](Architecture.md)); optional persistence layer if a real need emerges. |

---

## 15. Success criteria

| ID | Criterion | Measure |
|---|---|---|
| SC-1 | Foundation documented | The four documents are reviewed and adopted by the owner; open questions are resolved or consciously deferred. |
| SC-2 | Stack validated | Prototype 001 runs ideal projectile motion with Pint units, compares to the analytical solution, and passes pytest validation tests ([Plan.md](Plan.md) M1). |
| SC-3 | Scientific integrity | Each *implemented* lab has a model card, disclosed assumptions, and validation tests per SCI-005; no feature is described as validated beyond what has been run. |
| SC-4 | Single core | No physics code in `interface/`; headless tests exercise every lab. |
| SC-5 | Reproducibility | A saved experiment re-runs to the same result within documented tolerance on the same environment. |
| SC-6 | First release | All five labs implemented to R1 capability, with validation tests, model cards and bibliography. |
| SC-7 | Submission | A working, honestly-scoped snapshot, README, thumbnail and demonstration video delivered before 30 Nov 2026, 4:29 PM IST. |
| SC-8 | Repository hygiene | MIT licence, `.gitignore`, pinned dependency snapshot, README; repository remains private during development. |

---

## 16. Risks and constraints

### 16.1 Constraints [C]

Approved stack only; Python 3.14 (GIL-enabled); desktop-first; no database; repository private; MIT for original code; scientific accuracy above all; fixed deadline 30 Nov 2026, 4:29 PM IST; single-owner project.

### 16.2 Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| RK-01 | **Schedule:** five rigorously validated labs plus GUI are unrealistic in the ~15 days remaining. | High | High | Tiered submission snapshot with cut lines ([Plan.md §13](Plan.md)); never compromise accuracy to hit a date; no unimplemented claims. |
| RK-02 | Scientific error from an unverified equation or misread reference. | Medium | High | Verify each equation against its source before coding (SCI-009); independent validation references (SCI-021). |
| RK-03 | Visual appeal tempts approximation (e.g. a fudge factor for drag). | Medium | High | SCI-016/017; review checklist in Definition of Done. |
| RK-04 | Numerical pitfalls: energy drift, chaos, stiff or singular dynamics, close encounters. | High | Medium | Method rationale and diagnostics; symplectic option; explicit warnings (FR-309). |
| RK-05 | Python 3.14 / library compatibility or new-release regressions. | Low–Medium | Medium | Dependency snapshot; do not upgrade silently; record versions in run records. |
| RK-06 | PySide6 licensing implications for distribution. | Medium | Medium | Review before distribution ([Architecture.md §16](Architecture.md)); defer packaging. |
| RK-07 | Reference sourcing: the supplied references are generic (e.g. "OpenStax") and lack exact titles/editions/chapters. | High | Medium | Collect exact references as a research task ([Plan.md §6](Plan.md)); never invent details. |
| RK-08 | Solo-developer bandwidth; documentation drift. | Medium | Medium | Lean scope; documents cross-referenced and updated at milestone close. |
| RK-09 | Duplicated plotting code across PyQtGraph and Matplotlib. | Medium | Low | Both consume the same `Result`; thin plotting functions; no physics in either. |
| RK-10 | User misinterpretation of visuals (e.g. field-line density, animation time-scaling). | Medium | Medium | Physics panel and disclosures (FR-007, FR-512, FR-408). |
| RK-11 | Submission rules (library restrictions, repository access) unknown to this drafting. | Unknown | High | Resolve OQ-001/OQ-002 immediately. |

---

## 17. Open questions

| ID | Question | Needed by | Related |
|---|---|---|---|
| OQ-001 | Does the Code in Place X final-project handout restrict allowed libraries, runtime, or submission format? (The handout was not supplied; only the deadline was.) | Before M1 | RK-11, Plan §12 |
| OQ-002 | How will submission reviewers access the work given the repository is private (e.g. demonstration video, other handout-sanctioned means)? **The repository stays private; this is about what the handout requires.** | Before submission prep | Plan §12 |
| OQ-003 | Is the first release identical to the 30 Nov submission snapshot, or does it extend beyond the deadline? | Immediately | SC-6, SC-7, Plan §13 |
| OQ-004 | Wave model: confirm 1-D linear non-dispersive (ideal string) as the first model, and which parameters are independent (f, λ, v). | Before M8 | FR-402 |
| OQ-005 | Electric Field Lab dimensionality: planar slice of 3-D point charges (proposed) vs a genuinely 2-D (logarithmic-potential) model; true 3-D surfaces deferred. | Before M7 | FR-507 |
| OQ-006 | Which sourced data may be used for presets (g of other bodies, air density, solar-system masses/orbits)? Until decided, only user-entered values and Earth standard gravity (a defined conventional value) are offered, plus dimensionless canonical test cases. | Before presets | SCI-007 |
| OQ-007 | Constants provider: hand-curated module transcribed from NIST CODATA 2022, `scipy.constants`, or Pint's built-ins? Which CODATA edition does the installed SciPy actually use? Only one provider may be authoritative. | Before M1 | SCI-011/012 |
| OQ-008 | Experiment file format and location (proposed: versioned JSON in a user-chosen folder). | Before M4 | NFR-104 |
| OQ-009 | Documentation location (proposed: these four documents and model cards under `docs/`) and whether a documentation generator is ever wanted (none approved). | M0 | — |
| OQ-010 | Target operating systems beyond macOS. | Before packaging | FR-001 |
| OQ-011 | Threading policy for long simulations (worker thread vs synchronous). | Before M3 | NFR-005 |
| OQ-012 | Performance targets (to be measured in Prototype 001). | After M1 | NFR-005 |
| OQ-013 | Maximum N for N-body and maximum number of charges. | After benchmarks | FR-303, FR-502 |
| OQ-014 | Primary textbook/reference for pendulum mechanics and gravitational systems (the specification lists SymPy documentation for pendulums, which is an implementation reference rather than a physics authority, and "Newtonian mechanics" for gravity). Exact OpenStax titles, editions and chapters also needed. | Before each lab's model card | SCI-015 |
| OQ-015 | Dependency snapshot method (`pip freeze` vs pip-tools using the existing `requirements.in`). | M0 | [Setup.md §9](Setup.md) |
| OQ-016 | GUI test approach (plain pytest with an offscreen Qt platform vs adding `pytest-qt`, which would be a new dependency). | Before M3 | NFR-007 |
| OQ-017 | Package layout: top-level `core/`, `interface/`, `laboratories/` (current) vs a single importable `labbench` package with `pyproject.toml` (relevant to packaging and name collisions). | Before M1 | [Architecture.md §15](Architecture.md) |
| OQ-018 | PySide6 distribution route (LGPL compliance vs commercial) and whether binary distribution is intended at all. | Before any distribution | NFR-009 |

---

## Appendix A — Source reconciliation register

The additional specification is the latest authority for title, tagline, mission, vision layers, first-release principles, laboratory descriptions, the Scientific Integrity Protocol, the reference hierarchy, initial references and development philosophy. The master prompt supplies technical context. Where they differed, nothing was silently chosen:

| ID | Topic | Master prompt | Additional specification | Resolution |
|---|---|---|---|---|
| D-01 | Tagline | "Experiment. Simulate. **Analyse.** Understand." | "Experiment. Simulate. Understand." | Specification is authoritative → *Experiment. Simulate. Understand.* Analysis remains a capability (FR-005, FR-015). |
| D-02 | Subtitle | "An **Open-Source** Computational Physics Laboratory" | "An **Interactive** Computational Physics Laboratory" | Specification used; open-source intent preserved in the mission and OBJ-5. |
| D-03 | Primary audience | Researchers primary; students secondary | Students, enthusiasts, curious minds | Broad audience primary; researchers kept as an important advanced-user group (per established decision). |
| D-04 | Python version | 3.14 | "Python 3.15/14" | **3.14**, GIL-enabled; no silent move to 3.15 (established decision). |
| D-05 | Tkinter | Not mentioned | Listed in Python ecosystem | **Not introduced** (established decision). GUI is PySide6. |
| D-06 | Database/pandas | SQLite/PostgreSQL/pandas optional | Candidates listed | **No database and no pandas in R1** (established decision); file-based persistence proposed. |
| D-07 | GUI | PySide6 approved | "PySide6 / alternatives, PyInstaller" | PySide6 only; PyInstaller deferred. |
| D-08 | Scope breadth | Five labs first release; optics etc. long term | Layer 1 mentions "mechanics, waves, optics, electricity and more" | Optics is Layer-1 vision, **not** R1. |
| D-09 | Integrity protocol | Nine-point list (adds explicit initial conditions, references) | Seven-point protocol | SIP-1…7 adopted verbatim as SCI-001…007; master's additions retained as SCI-008/009 (additive, no conflict). |
| D-10 | Lab descriptions | Master superset (e.g. wave-speed visualisation, field lines, equipotentials) | Shorter (e.g. "forces" for electric labs) | Union adopted: spec's "forces" added (FR-508); master's extras retained. |
| D-11 | Initial references | Generic list | OpenStax (projectile, waves, fields, potential); SymPy Mechanics for pendulum; "Newtonian mechanics… to be independently documented" for gravity | Retained as supplied, **not embellished**. Gaps recorded (OQ-014): no exact titles/editions; SymPy docs are an implementation reference; gravity has no external reference yet. |
| D-12 | Constants | NIST/CODATA | 2022 CODATA initial dataset, record edition and source | **CODATA 2022**, provenance recorded (SCI-011). |
| D-13 | MIT sources | MIT OCW listed | Distinguish MIT research / course material / MIT-hosted repos | Adopted as SCI-020. |
| D-14 | Showcase | Repository must stay private | Next step 6 lists a GitHub repository, README, thumbnail, video for the showcase | Possible tension, **unresolved** → OQ-002. Repository is not made public by these documents. |
| D-15 | Prototype order | Prototype 001 = projectile first | "First release selection" listed as a later step | Master's prototype-first sequence used; all five labs remain confirmed (spec says selection of experiments was part of next steps, but the master states them as confirmed and non-removable). |

---

## Appendix B — Glossary

| Term | Meaning |
|---|---|
| Laboratory (lab) | A self-contained physics domain with models, validation and a view (e.g. Projectile Motion). |
| Model | A defined mathematical description of a physical system with documented assumptions. |
| Model card | The documentation record of a model (SCI-009). |
| Configuration | Complete specification of a run: model, parameters, initial conditions, solver settings. |
| Run / Result | One execution of a configuration / its numerical output plus diagnostics and metadata. |
| Run record | A saved configuration plus result metadata and environment provenance. |
| Explore / Experiment Mode | The two interaction modes (§7). |
| Submission snapshot | The state of the project submitted for Code in Place X. |
| CODATA | Committee on Data for Science and Technology; source of recommended fundamental constants. |
