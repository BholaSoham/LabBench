# Projectile Motion Model

**Module:** `labbench.laboratories.projectile.model`
**Status:** Phase 1 — Projectile Model
**Model type:** Two-dimensional classical projectile motion

## 1. Overview

The Projectile Motion Model calculates the position, velocity, speed, maximum height, total flight time, and horizontal displacement of an ideal projectile.

The model uses analytical equations of classical mechanics. It is independent of the graphical interface and is designed to be reusable by the LabBench simulation engine.

## 2. Physical Assumptions

The model assumes:

- Motion takes place in two dimensions: horizontal \(x\) and vertical \(y\).
- Gravitational acceleration is constant and acts vertically downward.
- Air resistance and other aerodynamic effects are neglected.
- The ground is a flat horizontal surface at \(y=0\).
- The projectile begins at an initial height \(h\geq 0\).
- The launch angle is measured counterclockwise from the positive horizontal \(x\)-axis.
- Time represents elapsed time after launch and must satisfy \(t\geq 0\).

These assumptions describe ideal projectile motion. Real-world trajectories may differ because of air resistance, wind, varying gravitational fields, and other effects.

## 3. Input Parameters

| Parameter | Symbol | Unit | Constraint |
|---|---|---|---|
| Initial speed | \(v_0\) | m/s | Finite, non-negative |
| Launch angle | \(\theta\) | degrees | Finite |
| Initial height | \(h\) | m | Finite, non-negative |
| Gravitational acceleration | \(g\) | m/s² | Finite, strictly positive |
| Elapsed time | \(t\) | s | Finite, non-negative |
| Sampling interval | \(\Delta t\) | s | Finite, strictly positive |

The launch angle is not restricted to the interval \(0^\circ\) to \(360^\circ\). Negative angles and angles greater than \(360^\circ\) are mathematically valid.

Boolean values are not accepted as numerical inputs.

## 4. Mathematical Model

### 4.1 Initial velocity components

The initial velocity is resolved into horizontal and vertical components:

\[
v_{0x}=v_0\cos(\theta)
\]

\[
v_{0y}=v_0\sin(\theta)
\]

The implementation accepts the launch angle in degrees and converts it as required for trigonometric calculations.

### 4.2 Acceleration

Under the constant-gravity assumption:

\[
a_x=0
\]

\[
a_y=-g
\]

There is no horizontal acceleration.

### 4.3 Velocity as a function of time

The horizontal velocity remains constant:

\[
v_x(t)=v_{0x}
\]

The vertical velocity changes due to gravity:

\[
v_y(t)=v_{0y}-gt
\]

### 4.4 Position as a function of time

Horizontal position:

\[
x(t)=v_{0x}t
\]

Vertical position:

\[
y(t)=h+v_{0y}t-\frac{1}{2}gt^2
\]

The initial horizontal position is taken as zero.

### 4.5 Time to maximum height

At the apex of an upward trajectory, vertical velocity is zero:

\[
v_y(t_{\max})=0
\]

Therefore, for an upward launch:

\[
t_{\max}=\frac{v_{0y}}{g}
\]

For horizontal or downward launches, the projectile does not rise above its initial height. The model returns zero:

\[
t_{\max}=\frac{\max(v_{0y},0)}{g}
\]

In these cases, zero indicates that there is no ascent phase; it does not represent a later apex.

### 4.6 Maximum height

For an upward launch, the additional height gained is:

\[
\Delta H=\frac{v_{0y}^2}{2g}
\]

The maximum height relative to the ground is:

\[
H=h+\frac{\max(v_{0y},0)^2}{2g}
\]

### 4.7 Total flight time

Flight ends when the projectile reaches ground level:

\[
y(T)=0
\]

Substituting the vertical position equation:

\[
h+v_{0y}T-\frac{1}{2}gT^2=0
\]

The physically relevant non-negative solution is:

\[
T=\frac{v_{0y}+\sqrt{v_{0y}^2+2gh}}{g}
\]

#### Numerical stability

For downward launches from a positive initial height, the numerator can suffer from floating-point cancellation because the two terms are close in magnitude.

To reduce this issue, the implementation uses the algebraically equivalent expression:

\[
T=\frac{2h}{\sqrt{v_{0y}^2+2gh}-v_{0y}}
\]

when \(v_{0y}<0\) and \(h>0\).

This avoids subtracting two nearly equal quantities in the original expression.

Special cases include:

- A projectile starting at ground level with zero vertical velocity has a flight time of zero.
- A projectile launched downward from ground level has a flight time of zero.
- A projectile starting above ground level with zero initial speed falls under gravity.

### 4.8 Horizontal range

The horizontal displacement at the end of flight is:

\[
R=v_{0x}T
\]

This is a **signed horizontal displacement**, not necessarily a non-negative distance.

A projectile travelling in the negative horizontal direction therefore has a negative range.

### 4.9 Speed as a function of time

The magnitude of velocity is:

\[
v(t)=\sqrt{v_x(t)^2+v_y(t)^2}
\]

## 5. Trajectory Sampling

The `trajectory_points` function generates position samples along the projectile's trajectory.

The sampling interval must be finite and strictly positive.

The generated trajectory includes:

- The initial position.
- Intermediate positions separated by the requested sampling interval.
- The exact final position at the calculated flight time.

If the sampling interval does not divide the total flight time evenly, the final point is explicitly evaluated at the calculated flight time.

For a positive flight duration, this final point lies at ground level. If the flight time is zero, the initial and final positions coincide.

The implementation also checks for invalid or excessively large sampling counts before generating the list.

## 6. Input Validation and Error Handling

The model validates numerical inputs before performing calculations.

Validation includes:

- Rejecting boolean values.
- Rejecting non-numeric inputs.
- Rejecting NaN and infinite values.
- Rejecting values outside the permitted physical domain.
- Rejecting zero or negative gravitational acceleration.
- Rejecting non-positive trajectory sampling intervals.

Invalid inputs raise `ValueError`.

The validation logic is centralised in the private helper `_validate_finite`, reducing duplication across public model functions.

## 7. Numerical and Physical Considerations

The model uses Python floating-point arithmetic.

Although the equations are analytical, their numerical evaluation is subject to finite-precision limitations.

The implementation addresses an important cancellation risk in the flight-time calculation for downward launches from positive heights.

The implementation also checks the sampling-step calculation for non-finite values and overflow. It checks that the requested number of samples does not exceed the maximum representable list size.

No arbitrary practical memory limit is currently imposed on trajectory generation. Extremely small sampling intervals can therefore still request very large lists and may exhaust available memory.

## 8. Verification and Testing

The model is tested independently of the graphical interface.

The test suite covers:

- Input validation and invalid numerical values.
- Boundary conditions and zero-speed cases.
- Upward, horizontal, and downward launches.
- Non-zero initial heights.
- Flight-time and maximum-height calculations.
- Horizontal displacement and velocity calculations.
- Numerical stability for downward launches.
- Trajectory endpoint handling.
- Relationships between independently calculated physical quantities.
- Analytical reference cases.

Three analytical reference scenarios are included:

1. **Oblique launch:** \(v_0=20\text{ m/s}\), \(\theta=30^\circ\), \(h=0\), \(g=10\text{ m/s}^2\).
2. **Horizontal launch:** \(v_0=10\text{ m/s}\), \(\theta=0^\circ\), \(h=20\text{ m}\), \(g=10\text{ m/s}^2\).
3. **Downward vertical launch:** \(v_0=10\text{ m/s}\), \(\theta=-90^\circ\), \(h=20\text{ m}\), \(g=10\text{ m/s}^2\).

These cases provide independently derived analytical values against which the implementation can be checked.

The test suite currently contains **111 passing tests**.

## 9. Known Limitations

The current model does not include:

- Air resistance or drag coefficients.
- Wind or atmospheric effects.
- Variable gravitational acceleration.
- Non-flat terrain or moving landing surfaces.
- Three-dimensional projectile motion.
- Relativistic or non-classical effects.

These may be considered in future extensions.

## 10. Architectural Boundary

The Projectile Motion Model is a scientific computation module.

It must remain independent of the user interface and must not import GUI libraries such as PySide6, PyQtGraph, or Matplotlib.

The model provides calculations and numerical results. Simulation orchestration and presentation belong to separate architectural layers.

This separation allows the same physics model to be reused by different interfaces, experiments, and simulation workflows.