# LabBench — Project Development and Implementation Plan

**An Interactive Computational Physics Laboratory** · *Experiment. Simulate. Understand.*

| Field | Value |
|---|---|
| Document | `Plan.md` |
| Version | 0.1.0-draft |
| Date | 15 November 2026 (Sunday) |
| Status | Draft for owner review |
| Related | [PRD.md](PRD.md) · [Architecture.md](Architecture.md) · [Setup.md](Setup.md) |

Labels: **[C]** confirmed · **[P]** proposed · **[F]** future · **[Q]** open question ([PRD §17](PRD.md)).

---

## 1. Planning basis

| Item | Fact |
|---|---|
| Fixed deadline [C] | **Code in Place X final project: 30 November 2026, 4:29 PM IST** (Monday). |
| Time remaining from this document's date | 15 calendar days. |
| Current state | Environment imports verified only; repository skeleton exists; no code, tests or validation. |
| Owner's stated intent [C] | Documentation and project foundation first; coding is not starting immediately; first implementation milestone is **Prototype 001 — Projectile Motion**. |
| Non-negotiable [C] | Scientific accuracy. A missed feature is acceptable; an inaccurate or overclaimed one is not. |
| Calendar caveat | The schedule below assumes these documents are adopted on **15 Nov 2026**; if adoption slips, re-baseline from the cut lines in [§13](#13-scope-tiers-and-cut-lines). |

**Central realism statement.** Five laboratories, each with documented equations, justified numerics, four validation layers and GUI integration, plus Experiment Mode, are a first-release goal [C]. They are **not achievable to that standard in 15 days** by one person. This plan therefore separates the **first release** (all five labs, no fixed date) from the **CiP X submission snapshot** (a smaller, honest, working subset by 30 Nov) — see [§13](#13-scope-tiers-and-cut-lines) and OQ-003. No advanced research features (chaos analytics, custom models, browser interface) are promised before the deadline.

---

## 2. Project phases

| Phase | Name | Scope | Timing |
|---|---|---|---|
| **0** | Immediate project setup | Documentation, repo hygiene, dependency snapshot, decisions on blocking open questions. | 15–17 Nov |
| **1** | First working prototype | Prototype 001 — Projectile Motion; stack validation. | 18–22 Nov |
| **2** | First-release implementation | GUI shell, Experiment Mode, then labs in the order of [§5](#5-laboratory-implementation-order). | From 23 Nov; **extends beyond the deadline** |
| **S** | Submission preparation | Date-bound; overlaps Phase 2's end. | 28–30 Nov |
| **3** | Long-term scientific sandbox | [F] Custom models, advanced domains, browser. | Not scheduled |

```mermaid
gantt
    title LabBench plan to CiP X submission (dates 2026, IST)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Phase 0 Foundation
    M0 Documentation and foundation        :m0, 2026-11-15, 3d
    section Phase 1 Prototype
    M1 Prototype 001 Projectile ideal      :m1, 2026-11-18, 3d
    M2 Projectile with drag                :m2, 2026-11-21, 2d
    section Phase 2 Implementation
    M3 GUI shell and Explore Mode          :m3, 2026-11-23, 3d
    M4 Experiment Mode minimal             :m4, 2026-11-25, 2d
    M5 Pendulum lab simple then double     :m5, 2026-11-26, 2d
    Feature freeze                         :milestone, ff, 2026-11-27, 0d
    section Submission
    MS Submission preparation              :ms, 2026-11-28, 2d
    Final verification and submit          :crit, sub, 2026-11-30, 1d
```

Decision checkpoints: **CP1** Tue 17 Nov · **CP2** Sat 21 Nov · **CP3** Wed 25 Nov · **CP4 / feature freeze** Fri 27 Nov (see [§13](#13-scope-tiers-and-cut-lines)). Durations are windows, not effort estimates; no effort figures are claimed.

---

## 3. Milestones

Every milestone closes only when its **exit criteria** are met and the [Definition of Done](#15-definition-of-done) applies. Requirement IDs refer to the [PRD](PRD.md).

### Phase 0 — Immediate project setup

**M0 — Documentation and foundation** (15–17 Nov)

| Deliverable | Notes |
|---|---|
| The four documents reviewed, corrected, committed (proposed in `docs/`) | Resolve or consciously defer open questions; log decisions. |
| Decisions on **blocking** questions: OQ-001, OQ-002, OQ-003, OQ-007, OQ-015, OQ-017 | Handout rules and package layout must be settled before code spreads. |
| `requirements.txt` generated from the verified environment | [Setup.md §9](Setup.md). |
| `.gitignore` verified; README stub | Stub states honestly that the project is pre-implementation. |
| Bibliography skeleton in `docs/` | Exact titles/editions to be filled from real sources only. |

*Exit:* documents committed to `main`; `pip check` clean; snapshot committed; blocking OQs answered or deferred with a recorded reason. **CP1.**

### Phase 1 — First working prototype

**M1 — Prototype 001: Projectile Motion (ideal)** (18–20 Nov) → [§4](#4-prototype-001)

**M2 — Projectile with air resistance** (21–22 Nov) — FR-105…107, FR-111, FR-112; linear drag validated against its closed form; quadratic drag validated by convergence, limiting cases and energy behaviour; units for ρ, C_d, A, m. *Exit:* model card complete for projectile; all projectile R1 validation tests pass; assumptions (no wind, no Magnus, constant ρ and C_d…) documented. **CP2** (Sat 21 Nov) decides whether M1 passed in time to proceed as planned.

### Phase 2 — First-release implementation

| ID | Milestone | Window | Key requirements | Exit criteria (summary) |
|---|---|---|---|---|
| **M3** | GUI shell + Explore Mode for Projectile | 23–25 Nov | FR-001/002/004/006/007/008/009/010/017 | PySide6 window launches; parameter panel generated from parameter specs; PyQtGraph trajectory + velocity plots; Physics panel shows equations/assumptions/limitations; **no physics in `interface/`** (import-boundary test passes). |
| **M4** | Experiment Mode (minimal) | 25–26 Nov | FR-005/011/012/015, NFR-101…106 | Save configuration to a versioned file, re-load, re-run, reproduce within tolerance; run record with provenance. |
| **M5** | Pendulum lab: simple, then double | 26–27 Nov | FR-201…210 | Simple pendulum exact + small-angle with elliptic-integral reference comparison; double pendulum derived symbolically and energy-validated **if time permits**. |
| M6 | Gravitational lab: two-body → N-body | After submission (no date committed) | FR-301…310 | Kepler validation; method-vs-drift comparison; symplectic integrator validated. |
| M7 | Electric Field lab | After submission | FR-501…512 | Coulomb/superposition/E = −∇V checks; singularity policy disclosed. |
| M8 | Wave lab | After submission | FR-401…409 | Wave-model decision (OQ-004); relation and superposition tests. |
| M9 | First-release hardening | After M8 | SC-6 | All five labs complete with model cards, validation, bibliography, licence notices; packaging question reviewed (OQ-018). |

*Post-submission milestones have no committed dates; they are scheduled after the deadline outcome is known.* Chaos analytics (FR-211) and experiment comparison (FR-014) are R2.

### Phase S — Submission preparation

**MS — Submission preparation** (28–30 Nov) → [§12](#12-cip-x-submission-preparation).

---

## 4. Prototype 001

**Purpose:** validate the approved technology stack end to end on the simplest honest model before expanding to all five labs [C].

### 4.1 Scope [C]

1. Ideal projectile motion (no air resistance).
2. NumPy for numerical calculations.
3. Comparison of numerical results against analytical kinematics.
4. Trajectory visualisation with Matplotlib.
5. Units handled with Pint.
6. Automated pytest tests.
7. *(Eventually)* PySide6 integration — covered by M3, not M1.

### 4.2 Work breakdown [P]

| Step | Output |
|---|---|
| 1 | **Verify first:** write the projectile model card section — equations, parameters, units, assumptions — and check every equation against the cited reference (OpenStax; exact title/edition/chapter recorded). |
| 2 | Minimal `core/` pieces needed *only* by this prototype: the unit registry and the constants entry for standard gravity handling per OQ-006 decision. (Extract-on-second-use, AP-5.) |
| 3 | Projectile configuration + parameter specifications with units/ranges. |
| 4 | Analytical solution (kinematics), plus an *independent* hand-computed reference set for tests (SCI-021). |
| 5 | Numerical solution path via the shared numerical layer, with a recorded method and tolerances. |
| 6 | Derived quantities: maximum height, flight time, range. |
| 7 | pytest validation: numerical vs analytical, zero-gravity limit, launch-angle symmetry, convergence with tighter tolerances. Tolerances justified in writing. |
| 8 | Matplotlib trajectory plot from `Result` arrays only. |
| 9 | Stack spike (recommended): confirm PySide6 + PyQtGraph interoperate under Python 3.14 with an *offscreen* smoke test — this is a stack check, not GUI implementation. |
| 10 | Benchmark the run time (feeds OQ-012) and record library versions. |

### 4.3 Exit criteria

- All Prototype 001 tests pass; every tolerance is justified.
- The numerical-vs-analytical error is reported honestly with the method and tolerances used — **no accuracy guarantee is stated**.
- Plot data equals `Result` data; units appear on axes.
- Model-card draft exists and references real sources only.
- A written note records which parts of the stack were exercised (NumPy, Pint, Matplotlib, pytest, and optionally the Qt/PyQtGraph spike) and which are **still unproven** (SymPy, solve_ivp events, full GUI).

### 4.4 Not in Prototype 001
Drag, GUI, Experiment Mode, SymPy, any other lab, persistence, packaging.

---

## 5. Laboratory implementation order

Proposed [P]; the owner's order of confirmation is not implied. Rationale: group labs by computational pattern so shared code is extracted once ([Architecture.md §7](Architecture.md)).

| Order | Lab | Pattern | Why here |
|---|---|---|---|
| 1 | Projectile Motion | A — IVP trajectories | Prototype 001; simplest analytic references; proves the stack. |
| 2 | Pendulum and Oscillations | A | Reuses the IVP layer; adds SymPy (Lagrangian), energy diagnostics, special-function reference. |
| 3 | Gravitational Systems | A | Reuses IVP layer; adds symplectic integration and drift analysis — highest numerical rigour, so it benefits from a mature core. |
| 4 | Electric Field | B — grid field evaluation | Analytic evaluation; introduces singularity masking and field-line tracing. |
| 5 | Waves | B | Reuses grid/animation patterns; blocked on the wave-model decision (OQ-004). |

**Alternative at CP3:** if a faster visual second lab is wanted for the submission, Electric Field (closed-form, no integrator risk) may precede Pendulum; this trades reuse of the IVP layer for earlier breadth. The choice is the owner's.

### 5.1 Scientific validation milestones per lab

| Lab | Validation milestone (all *planned*; none done) |
|---|---|
| Projectile | Closed-form match (ideal); linear-drag closed form; b→0 recovers ideal; convergence; angle symmetry; drag dissipates energy. |
| Pendulum | Small-angle agreement at small amplitude; exact period vs elliptic-integral reference; undamped energy conservation; double-pendulum energy and independent EOM cross-check. |
| Gravitational | Kepler period/energy relations; momentum and angular-momentum conservation; integrator-order convergence; drift comparison (general-purpose vs symplectic). |
| Electric | Coulomb scaling; superposition; **E** = −∇V consistency; symmetry/zero-field cases; field-line termination behaviour. |
| Wave | v = fλ; superposition identity; standing-wave nodes and bounded-string modes. |

---

## 6. Scientific research activities

Research tasks gate implementation: **no equation is coded before it is checked against its source** (SCI-009). Record only what has actually been read.

| ID | Activity | Needed before | Source class (per SCI-015) |
|---|---|---|---|
| RS-01 | Retrieve and record **exact NIST CODATA 2022** values, uncertainties, exact/measured status for needed constants (G, ε₀ or Coulomb constant, c if used); record edition, URL, date. | M1/M6/M7 | Dataset (NIST/CODATA) |
| RS-02 | Resolve constants provider (OQ-007), including which CODATA edition the installed SciPy holds. | M1 | Library documentation |
| RS-03 | Identify exact OpenStax titles, editions, chapters for projectile motion, waves/interference, electric field, electric potential. | Each lab's model card | Educational |
| RS-04 | Select a primary pendulum reference (the supplied SymPy Mechanics documentation is an implementation reference, not a physics authority) and a gravitational reference (OQ-014). | M5/M6 | Educational / peer-reviewed |
| RS-05 | Read SciPy `solve_ivp` documentation for method behaviour, events and dense output; record version. | M2 | Library documentation |
| RS-06 | Study SymPy mechanics documentation for Lagrangian derivation of the double pendulum. | M5 | Library documentation |
| RS-07 | Survey symplectic integration and N-body numerical practice; select a validation reference case. Candidate: the periodic figure-eight three-body solution — **source must be located and verified before citing**. | M6 | Peer-reviewed / preprint |
| RS-08 | Decide wave model and parameter independence (OQ-004). | M8 | — |
| RS-09 | Decide sourced preset data policy (OQ-006). | Before presets | — |
| RS-10 | For each source: record class, version/edition, URL, **licence**, and relevance; distinguish MIT research / OCW / MIT-hosted repositories (SCI-020). | Ongoing | — |

Outputs go to the bibliography in `docs/`. **Never** record a citation, DOI, author or title you have not verified.

---

## 7. Technology integration sequence

| Technology | First exercised in | Risk it retires | Proof of integration |
|---|---|---|---|
| NumPy | M1 | Array/vector basics | Prototype tests |
| Pint | M1 | Boundary unit handling, dimensional checks | Unit tests incl. dimension errors |
| pytest | M1 | Validation harness, markers | Passing validation/convergence tests |
| Matplotlib | M1 | Static plots from `Result` | Visual-layer test |
| PySide6 + PyQtGraph | M1 (offscreen spike) → M3 | Qt on Python 3.14/macOS; interop | Offscreen smoke test; M3 window |
| SciPy `solve_ivp` | M2 | Events, tolerances, dense output | Drag convergence tests |
| SymPy | M5 | Symbolic derivation workflow, runtime/dev split (ADR-009) | Independent EOM cross-check |
| Custom symplectic integrator | M6 | Order of accuracy, drift behaviour | Convergence + Kepler tests |

Dependencies are not added beyond the eight without a demonstrated need and approval (AP-6).

---

## 8. GUI integration plan (M3 onward)

1. **Shell first:** main window, lab selector, Explore view for projectile; controls generated from parameter specs (no hard-coded ranges in UI).
2. **Rendering:** PyQtGraph for live plots; Matplotlib for exports and static figures.
3. **Panels:** Physics panel (equations, assumptions, limitations, references), numerical-diagnostics panel, validation-status indicator.
4. **Execution:** call the lab contract only; threading policy decided before M3 (OQ-011).
5. **Guardrails:** import-boundary test (no Qt in `core/`, `laboratories/`); visual-validation tests (plot arrays = `Result` arrays); no silent clamping (FR-016).
6. **Each new lab** adds a view in `interface/` consuming the same contract; no per-lab navigation hacks.

---

## 9. Testing plan

| Level | When | Content |
|---|---|---|
| Unit | Continuously | Units, parsing, helpers. |
| Validation | With each model | Analytical, conservation, independent references (SCI-021). |
| Convergence | With each numerical method | Error vs tolerance/step; order checks. |
| Visual | From M1/M3 | Plot data equals `Result`; labelled axes/units. |
| GUI smoke | From M3 | Offscreen Qt: window constructs, a run completes. |
| Regression | From M2 | Saved reference outputs with documented tolerances. |
| Environment | At snapshot/submission | Fresh-venv install + full test run ([Setup.md §15](Setup.md)). |

Rules: tolerances are justified, not tuned; long-horizon tests carry a `slow` marker; the full suite runs before every merge to `main` ([§11](#11-github-development-workflow)).

---

## 10. Documentation plan

| Artefact | Location [P] | When |
|---|---|---|
| README | root | Stub in M0; full version in MS. Must list **implemented vs not implemented** labs and validation status. |
| PRD, Architecture, Setup, Plan | `docs/` | Updated at each milestone close. |
| Model cards | `docs/laboratories/<lab>.md` | Drafted *before* implementation, completed at lab exit. |
| Bibliography + licence info | `docs/` | Started M0; extended per lab. |
| Validation notes | In model cards + test docstrings | With each test set. |
| Decision log (ADRs, OQ outcomes) | Architecture §15 / PRD §17 | When decisions are made. |
| CONTRIBUTING.md, CODE_OF_CONDUCT.md, issue templates | Root/`.github/` | **Not immediate** [C]; after the first release, before going public. |

---

## 11. GitHub development workflow

The repository **remains private** during development [C]; making it public is a separate, explicit future decision.

| Practice [P] | Detail |
|---|---|
| Branching | `main` stays working; short-lived `feature/<milestone>-<topic>` branches. |
| Pull requests | One per milestone/task even when working alone; the PR description carries a copy of the Definition-of-Done checklist for the change. |
| Commits | Small, imperative, scoped; docs and code separated where practical. |
| Merge gate | Tests pass (`python -m pytest`), `pip check` clean if dependencies changed, docs updated. |
| Issues/labels | One issue per milestone item; labels `lab:<name>`, `validation`, `docs`, `science-review`. |
| Tags | `prototype-001` at M1 exit; `cip-x-submission` at final submission. |
| Branch protection | Depends on GitHub plan for private repos — verify before relying on it. |
| Secrets | None in the repository; no tokens in files or history. |

Details of day-to-day commands: [Setup.md §11](Setup.md).

---

## 12. CiP X submission preparation

**Deadline: Monday 30 November 2026, 4:29 PM IST.** Target to submit by **10:00 IST** on 30 Nov, leaving buffer for upload or platform problems [P].

### 12.1 Unknowns to resolve *now* (the handout was not available when drafting)

- OQ-001: library/runtime/format restrictions in the handout.
- OQ-002: how reviewers see the work given the private repository. These documents do **not** change repository visibility.

### 12.2 Checklist [P]

| Item | Notes |
|---|---|
| Working snapshot runs on a clean environment | Fresh-venv install from `requirements.txt`; full pytest run ([Setup.md §15](Setup.md)). |
| README | What LabBench is; what works today; what does **not**; how to run; validation status; scientific-integrity statement; licence and third-party notice; no unimplemented claims. |
| Thumbnail | Taken from real application output. |
| Project description | Honest scope (e.g. "five laboratories planned; N implemented"). |
| Demonstration video | Scripted around implemented, validated features; show the Physics panel and validation indicator; no unvalidated claims. |
| Dependency snapshot refreshed and committed | After final tests. |
| Documentation synced | Four documents match the shipped state. |
| Tag `cip-x-submission` | After final verification. |
| Submission made with buffer | Confirm receipt if the platform offers it. |

### 12.3 Schedule

| Date (IST) | Activity |
|---|---|
| Fri 27 Nov | **Feature freeze (CP4):** only bug fixes, documentation and validation from here. |
| Sat 28 Nov | README, model-card completion, screenshots/thumbnail, full test run, fix defects. |
| Sun 29 Nov | Demonstration video, project description, snapshot refresh, fresh-clone install test. |
| Mon 30 Nov | Final verification; tag; submit by ~10:00 IST; the remaining hours are contingency only. |

---

## 13. Scope tiers and cut lines

All five labs remain confirmed first-release requirements [C]. For the **submission snapshot** only, work is ordered into tiers; lower tiers are cut first. A cut feature is **absent and said to be absent** — never faked or partially claimed.

| Tier | Contents | Target | Cut rule |
|---|---|---|---|
| **1 — Must** | M0 documentation; M1 Prototype 001; M2 drag; M3 GUI shell + Explore for projectile; honest README/video | By 25 Nov | Never cut. If CP2 shows M1 late, drop everything below Tier 1. |
| **2 — Should** | M4 Experiment Mode (save/load/reproduce) · M5 simple pendulum (exact + small-angle, energy, period reference) | By 27 Nov | Cut M4 or M5 if CP3 shows Tier 1 slipped; prefer keeping one fully validated lab over two half-validated ones. |
| **3 — Could** | Double pendulum (symbolic derivation + energy validation) | By 27 Nov | Cut first. |
| **4 — Post-submission** | Gravitational, Electric, Wave labs (M6–M8); chaos analytics; comparison; hardening | After 30 Nov | Not part of the snapshot unless the owner re-prioritises at CP3 (e.g. replacing M5 with the Electric lab). |

| Checkpoint | Date | Question |
|---|---|---|
| CP1 | Tue 17 Nov | Are blocking OQs settled? Is the snapshot committed? |
| CP2 | Sat 21 Nov | Did Prototype 001 pass its exit criteria? |
| CP3 | Wed 25 Nov | Is the GUI shell working? Which second lab, if any? |
| CP4 | Fri 27 Nov | Feature freeze: what exactly ships? |

---

## 14. Risks and dependencies

Project-level risks are in [PRD §16](PRD.md); schedule-specific ones:

| ID | Risk / dependency | Mitigation |
|---|---|---|
| PL-01 | Prototype 001 overruns (unit handling, test design, reference gathering). | CP2; Tier cut rules; keep Prototype scope exactly §4.1. |
| PL-02 | PySide6/PyQtGraph interplay problems discovered late on Python 3.14. | Offscreen stack spike in M1 (§4.2 step 9). |
| PL-03 | Reference gathering stalls model cards. | Research tasks (§6) scheduled *before* each lab; cards drafted first. |
| PL-04 | Constants provider decision (OQ-007) unresolved delays M1. | Decide in M0. |
| PL-05 | Pressure to over-claim in README/video. | Checklist §12.2; claims limited to run, validated results. |
| PL-06 | Unknown handout rules (OQ-001/002). | Resolve in M0 before design hardens. |
| PL-07 | Package layout churn (OQ-017). | Decide at CP1 before M1 code. |
| PL-08 | Late environment change or upgrade. | Freeze versions after M0 snapshot; upgrade only deliberately with tests. |
| PL-09 | Single-person bottleneck, illness or interruption. | Cut lines; keep `main` always working; frequent small merges. |
| PL-10 | Documentation falls behind code. | Update docs at each milestone close (Definition of Done). |

---

## 15. Definition of Done

### 15.1 For any change
- [ ] Meets its requirement IDs; no scope silently changed.
- [ ] Tests added/updated and passing (`python -m pytest`).
- [ ] No physics in `interface/`; import-boundary test passes.
- [ ] No new dependency without recorded justification and approval.
- [ ] Documentation updated.

### 15.2 For a model/laboratory
- [ ] Model card complete (SCI-009): equations verified **against the cited source before implementation**, parameters/units/ranges, initial conditions, assumptions, numerical method and rationale, error considerations, limitations, references with source class.
- [ ] Constants come from the single provider with provenance.
- [ ] Validation tests exist for the applicable layers (mathematical, numerical, physical, visual); tolerances justified; independent references used.
- [ ] Results disclose method, tolerances, limitations and numerical-accuracy indicators (SCI-006).
- [ ] No arbitrary factors, fabricated data or unsupported claims; visuals render only computed data (SCI-016/017).
- [ ] Validity-domain warnings in place; models without validation labelled **Unvalidated**.

### 15.3 For a milestone
- [ ] Exit criteria met; PR merged to `main`; tag applied where specified.
- [ ] Dependency snapshot regenerated if dependencies changed.
- [ ] Open questions updated; documents synchronised.

### 15.4 For the first release (SC-6)
- [ ] All five labs at R1 capability, each with model card, validation tests and bibliography entries.
- [ ] Explore and Experiment modes share one scientific core.
- [ ] Reproducibility demonstrated (SC-5); third-party notices compiled; PySide6 licensing reviewed (OQ-018).
- [ ] README, Setup, Architecture and Plan accurate.

### 15.5 For the CiP X submission
- [ ] §12.2 checklist complete; fresh-clone install and tests pass.
- [ ] README and video claim only what is implemented and validated.
- [ ] Repository still private; tag `cip-x-submission` applied; submitted before the deadline.

---

## 16. Long-term scientific sandbox development [F]

Not scheduled; not promised. Candidate directions, each requiring its own requirements and validation story: custom user-defined physical systems with safe expression handling; interconnected systems; optics and wider electromagnetism; quantum models; chaos diagnostics and research-oriented analysis; experiment comparison and data export; optional persistence upgrade; browser interface reusing the same core ([Architecture.md §14](Architecture.md)); packaging and CI after licence review. Public release of the repository, CONTRIBUTING/CODE_OF_CONDUCT and issue templates follow the first release as a separate decision.

---

## 17. Decisions needed from the owner (summary)

Full register: [PRD §17](PRD.md). Most urgent for this plan:

| Priority | Question | By |
|---|---|---|
| 1 | OQ-001 / OQ-002 — handout restrictions; reviewer access with a private repo. | M0 |
| 2 | OQ-003 — is the first release the submission snapshot or beyond it? | CP1 |
| 3 | OQ-017 — package layout and `pyproject.toml`. | CP1 |
| 4 | OQ-007 — constants provider; OQ-015 — snapshot method. | M0 |
| 5 | OQ-006 — sourced presets policy. | Before presets |
| 6 | OQ-011 / OQ-016 — threading and GUI-test approach. | Before M3 |
| 7 | OQ-004 / OQ-005 — wave model; electric-field dimensionality. | Before M8 / M7 |
