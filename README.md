
# PROTON DYNAMICS

### Computational Electrodynamics Simulation Laboratory

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Method](https://img.shields.io/badge/Method-RK4-orange)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Version](https://img.shields.io/badge/Version-2.0-green)
![Field](https://img.shields.io/badge/Physics-Electrodynamics-purple)

## Overview

PROTON DYNAMICS is a computational physics application designed
to investigate proton trajectories in uniform magnetic fields
using the fourth-order Runge-Kutta (RK4) method.

This project was developed as part of an undergraduate
Electrodynamics course at Universitas Negeri Malang, Indonesia.

The application integrates theoretical physics, numerical
methods, interactive visualization, and quantitative
validation within a modular Python architecture.

## Research Title

**Numerical Analysis of the Effects of Uniform Magnetic Field
Strength and Initial Velocity Angle on Proton Trajectories
Using the Fourth-Order Runge-Kutta Method**

## Research Objectives

- Investigate the effect of magnetic field strength.
- Analyze proton trajectories at different initial angles.
- Evaluate Larmor radius and cyclotron period.
- Investigate helical pitch and kinetic energy conservation.
- Validate numerical results against analytical solutions.
- Evaluate RK4 convergence and numerical stability.

## Physical Model

The proton motion is governed by the Lorentz force:

$$
\mathbf{F}=q(\mathbf{E}+\mathbf{v}\times\mathbf{B})
$$

For a uniform magnetic field without an electric field:

$$
m\frac{d\mathbf{v}}{dt}
=q(\mathbf{v}\times\mathbf{B})
$$

### Larmor Radius

$$
r_L=\frac{mv_0\sin\theta}{qB}
$$

### Cyclotron Period

$$
T_c=\frac{2\pi m}{qB}
$$

### Helical Pitch

$$
p=\frac{2\pi mv_0\cos\theta}{qB}
$$

### Kinetic Energy Conservation

$$
\frac{dE_k}{dt}
=q\mathbf{v}\cdot(\mathbf{v}\times\mathbf{B})=0
$$

## Main Features

- Interactive simulation dashboard
- Fourth-order Runge-Kutta solver
- Analytical trajectory solver
- Interactive 2D and 3D visualization
- Proton trajectory animation
- Magnetic field parameter analysis
- Initial velocity angle analysis
- Lorentz force vector visualization
- Kinetic energy conservation analysis
- Numerical error analysis
- RK4 convergence analysis
- Numerical stability analysis
- Parameter heatmaps
- CSV and interactive HTML export

## Simulation Parameters

| Parameter | Value |
|---|---|
| Particle | Proton |
| Magnetic field | 0.1, 0.5, 1.0, 2.0 T |
| Initial angle | 0, 30, 45, 60, 90 degrees |
| Initial velocity | 1,000,000 m/s |
| Electric field | 0 V/m |
| Simulation cycles | 3 |
| Steps per cycle | 192 |
| Total parameter scenarios | 20 |
| Numerical method | RK4 |

## Simulation Results

### Magnetic Field Variation

![Magnetic field variation](outputs/figures/01_medan_magnet.png)

### Three-Dimensional Proton Trajectories

![Proton trajectories](outputs/figures/02_sudut_3d.png)

### Larmor Radius Analysis

![Larmor radius](outputs/figures/03_radius_vs_B.png)

### Initial Angle Analysis

![Radius and pitch](outputs/figures/05_radius_pitch_vs_sudut.png)

### Energy Conservation

![Energy conservation](outputs/figures/06_deviasi_energi.png)

### Numerical Convergence

![RK4 convergence](outputs/figures/08_konvergensi.png)

### Lorentz Force Analysis

![Lorentz force](outputs/figures/13_gaya_lorentz.png)

### RK4 Stability

![RK4 stability](outputs/figures/14_stabilitas_RK4.png)

## Numerical Validation

Baseline configuration:

- Magnetic field: 0.5 T
- Initial angle: 45 degrees
- Initial velocity: 1,000,000 m/s

| Indicator | Result |
|---|---:|
| Larmor radius | 1.476394 cm |
| Cyclotron period | 131.18895 ns |
| Helical pitch | 9.27645 cm |
| Initial kinetic energy | 5.219842 keV |
| Position RMSE | 1.536243 nm |
| Maximum position error | 2.659697 nm |
| Maximum energy deviation | 4.912174e-7 % |
| Observed convergence order | 3.999988 |

The numerical results agree closely with the analytical
solution under the assumed idealized physical model.

The observed convergence order is consistent with the
theoretical fourth-order accuracy of RK4.

## Project Structure

```text
PROTON-DYNAMICS/
├── app.py
├── run_study.py
├── requirements.txt
├── README.md
├── UPDATE_V2.md
├── proton_dynamics/
│   ├── __init__.py
│   ├── physics.py
│   ├── numerical.py
│   ├── analysis.py
│   ├── visualization.py
│   ├── diagnostics.py
│   └── advanced_visualization.py
├── tests/
├── docs/
└── outputs/
    ├── data/
    ├── figures/
    └── interactive/
```

## Installation

Clone the repository:

```bash
git clone https://github.com/chelseadhea2403226-web/PROTON-DYNAMICS.git
cd PROTON-DYNAMICS
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python -m streamlit run app.py
```

Open the local dashboard:

http://localhost:8501

## Reproducing the Research

```bash
python run_study.py
```

The program generates simulation data, scientific figures,
and interactive visualizations in the outputs directory.

## Automated Testing

```bash
python -m pytest -q
```

## Scientific Limitations

- Uniform and time-independent magnetic field.
- Nonrelativistic particle motion.
- Single-proton approximation.
- No electric field.
- No particle collisions.
- No radiation losses.
- Validation against analytical solutions rather than
  experimental measurements.

## Technologies

- Python
- NumPy
- Pandas
- Matplotlib
- Plotly
- Streamlit
- Pytest
- Visual Studio Code

## Author

**Chelsea Dhea Amanda Kinanti**

Undergraduate Physics Student  
Department of Physics  
Faculty of Mathematics and Natural Sciences  
Universitas Negeri Malang, Indonesia

## Academic Information

Course: Electrodynamics  
Project: Computational Electrodynamics Simulation  
Year: 2026

## Academic Integrity

AI-assisted tools were used to support code development,
documentation, and technical review. The simulation results
were reproduced locally and compared against analytical
solutions.

## References

1. Griffiths, D. J. (2017). Introduction to Electrodynamics.
   Cambridge University Press.
2. Burden, R. L., Faires, J. D., & Burden, A. M. (2016).
   Numerical Analysis. Cengage Learning.
3. Ling, S. J., Moebs, W., & Sanny, J. (2016).
   University Physics Volume 2. OpenStax.
4. Hairer, E., Norsett, S. P., & Wanner, G. (1993).
   Solving Ordinary Differential Equations I. Springer.

---

**PROTON DYNAMICS V2.0**

Physics • Numerical Methods • Scientific Computing
