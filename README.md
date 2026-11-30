# 🔬 LabBench

### An Interactive Computational Physics Laboratory

**Experiment. Simulate. Understand.**

<p align="center">
  <img src="assets/screenshots/overview.png" alt="LabBench Overview" width="900">
</p>

<p align="center">
  <img src="assets/screenshots/multi-projectile.png" alt="LabBench Multi-Projectile Simulation" width="900">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.14.5-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/PySide6-Desktop%20GUI-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/License-MIT-C49A68?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/Status-Active%20Development-8FAF91?style=for-the-badge" alt="Active Development">
</p>

<p align="center">
  <em>A scientific workspace for exploring physical phenomena through mathematical modelling, computational simulation, and interactive visualisation.</em>
</p>

---

## 🌌 About

LabBench is an open-source, desktop-first computational physics laboratory designed to make physical phenomena easier to explore, simulate, and understand.

It brings together mathematical models, scientific computation, and interactive visualisation in a unified environment. Users can configure physical systems, run simulations, observe their behaviour, and investigate the quantities that describe them.

The long-term vision is to create an extensible scientific environment where students, enthusiasts, and technically curious users can experiment with physics through computation.

## ✨ Features

### 🚀 Projectile Motion Laboratory

The current primary interactive laboratory includes:

- Multiple simultaneous projectiles — up to three.
- Independent launch speeds, angles, and initial heights.
- Shared gravitational acceleration and simulation time step.
- Independent animation clocks.
- Overlaid trajectories with individual colours.
- Live projectile markers and persistent landing positions.
- Optional velocity vector visualisation.
- Horizontal, vertical, and resultant velocity vectors.
- Launch, apex, and landing annotations.
- Live telemetry for the selected projectile.
- Experiment comparison table.

### 📊 Scientific Visualisation

- Interactive trajectory plots.
- Animated simulation markers.
- Velocity components and resultant vectors.
- Live numerical telemetry.
- Comparison of simulation results.

### 🧩 Modular Architecture

- Separation of scientific computation and graphical presentation.
- Independent mathematical models for individual laboratories.
- Shared simulation execution and result handling.
- Testable scientific components.
- A foundation designed to accommodate additional laboratories.

---

## 🧪 Laboratories

LabBench is being developed as a collection of specialised physics laboratories powered by a shared computational foundation.

| Laboratory | Status |
|---|---|
| 🚀 Projectile Motion | <img src="https://img.shields.io/badge/Implemented-8FAF91?style=flat" alt="Implemented"> |
| 🌊 Wave Laboratory | <img src="https://img.shields.io/badge/Backend%20Implemented-Gold?style=flat" alt="Backend implemented"> <img src="https://img.shields.io/badge/GUI-In%20Progress-orange?style=flat" alt="GUI in progress"> |
| 🪐 Gravitational Systems | <img src="https://img.shields.io/badge/Planned-808080?style=flat" alt="Planned"> |

Each laboratory is developed around its own scientific model while sharing the common simulation infrastructure.

---

## 🖼️ Screenshots

### 🏠 Overview

<p align="center">
  <img src="assets/screenshots/overview.png" alt="LabBench Overview" width="900">
</p>

### 🚀 Projectile Motion Workspace

<p align="center">
  <img src="assets/screenshots/projectile-workspace.png" alt="Projectile Motion Workspace" width="900">
</p>

### 🎯 Multi-Projectile Simulation

<p align="center">
  <img src="assets/screenshots/multi-projectile.png" alt="Three simultaneous projectile trajectories" width="900">
</p>

### 📈 Live Telemetry and Experiment Comparison

<p align="center">
  <img src="assets/screenshots/telemetry-comparison.png" alt="Live telemetry and projectile comparison" width="900">
</p>

### 🧭 Trajectory and Velocity Visualisation

<p align="center">
  <img src="assets/screenshots/trajectory-detail.png" alt="Projectile trajectory with velocity vectors and annotations" width="900">
</p>

---

## 🛠️ Technology Stack

<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/PySide6-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/SciPy-8CAAE6?style=flat-square&logo=scipy&logoColor=white" alt="SciPy">
  <img src="https://img.shields.io/badge/Matplotlib-11557C?style=flat-square&logo=plotly&logoColor=white" alt="Matplotlib">
  <img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest">
  <img src="https://img.shields.io/badge/PyQtGraph-Scientific%20Plotting-555555?style=flat-square" alt="PyQtGraph">
  <img src="https://img.shields.io/badge/Pint-Units%20of%20Measurement-555555?style=flat-square" alt="Pint">
</p>

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| PySide6 | Desktop graphical interface |
| PyQtGraph | Interactive scientific plotting |
| NumPy | Numerical computation |
| SciPy | Scientific computing |
| Matplotlib | Scientific visualisation support |
| Pint | Physical units |
| pytest | Automated testing |

---

## 🏗️ Architecture

LabBench follows a modular architecture that separates scientific computation from graphical presentation.

The central simulation engine coordinates simulation execution and standardises results, while individual laboratory modules own their respective mathematical models and physical behaviour.

The graphical interface communicates with the computational layer through laboratory-specific simulation adapters.

This separation keeps physics implementations independent of the GUI and makes it possible to test scientific models without launching the desktop application.

### Architectural Principles

- Separation of scientific computation and presentation.
- Independent mathematical models for individual laboratories.
- Consistent simulation execution and result handling.
- Reusable computational infrastructure.
- Testable scientific components.
- Avoidance of unnecessary abstractions and framework complexity.

---

## 🚀 Getting Started

### 📋 Prerequisites

- Python 3.14.5 — development environment version.
- Git.
- A desktop environment capable of running PySide6 applications.

### 1. Clone the repository

```bash
git clone https://github.com/BholaSoham/LabBench.git
cd LabBench
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Launch LabBench

```bash
python main.py
```

---

## 🧪 Running Tests

LabBench uses pytest for automated testing.

Run the complete test suite:

```bash
pytest -q
```

Run the projectile laboratory tests:

```bash
pytest tests/laboratories/projectile -q
```

<p>
  <img src="https://img.shields.io/badge/Tests-1400%20Passed-8FAF91?style=flat-square&logo=pytest&logoColor=white" alt="1400 tests passed in previous full run">
</p>

*The badge reflects a previously completed full test run. Test counts may change as development continues.*

---

## 📁 Project Structure

```text
LabBench/
│
├── labbench/
│   ├── core/
│   │   ├── constants/
│   │   └── simulation/
│   │
│   ├── laboratories/
│   │   ├── projectile/
│   │   ├── waves/
│   │   └── gravitational/
│   │
│   └── interface/
│       ├── components/
│       ├── pages/
│       └── styles/
│
├── tests/
│   └── laboratories/
│
├── docs/
│
├── assets/
│   └── screenshots/
│
├── main.py
├── requirements.in
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── README.md
```

---

## 🗺️ Development Roadmap

LabBench is an actively developing project. The current release represents its working foundation, with additional laboratories and capabilities planned.

### ✅ Completed

- [x] Core simulation architecture.
- [x] Simulation engine and result handling.
- [x] Projectile motion mathematical model.
- [x] Projectile simulation adapter.
- [x] Interactive PySide6 desktop application.
- [x] Multi-projectile simulation.
- [x] Independent projectile animation.
- [x] Live telemetry and velocity vectors.
- [x] Trajectory annotations.
- [x] Simulation comparison table.
- [x] Wave simulation backend.

### 🔨 In Progress

- [ ] Wave Laboratory graphical interface.
- [ ] Integration of the Wave Laboratory with the desktop application.
- [ ] Further refinement of scientific visualisations.

### 🔭 Planned

- [ ] Gravitational Systems laboratory.
- [ ] Expanded scientific experiment workflows.
- [ ] Additional physical models and simulation capabilities.
- [ ] Improved experiment management and comparison tools.

---

## 🔬 Scientific Approach

LabBench aims to make computational physics approachable without hiding the mathematics behind its simulations.

The project is being developed with an emphasis on:

- Mathematical transparency.
- Separation of physical models and interface code.
- Reproducible simulation configurations.
- Automated testing.
- Explicit assumptions and limitations.

Scientific accuracy and validation are important development priorities. Numerical results should be interpreted within the assumptions and validity limits of the underlying physical model.

---

## 🤝 Contributing

Contributions, suggestions, and discussions are welcome!

If you would like to contribute:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Add or update tests where appropriate.
5. Submit a pull request describing your changes.

For substantial changes, opening an issue first is recommended so the proposed work can be discussed.

---

## 📜 License

LabBench is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for the complete license text.

---

## 🙌 Acknowledgements

Developed as a final project for **Stanford University's Code in Place X (2026)**.

Special thanks to the Code in Place community for providing the opportunity to learn, experiment, and build something meaningful.

---

<p align="center">
  <strong>LabBench</strong><br>
  <em>Experiment. Simulate. Understand.</em><br><br>
  <sub>Built with curiosity, mathematics, and Python. 🔬</sub>
</p>