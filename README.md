# From Maxwell's Equations to Programmable Photonic Circuits

*An Independent Computational Study of Waveguide Modes, Directional Coupling, and the Physical Limits of Photonic Circuit Calibration*

## Overview

### Final Technical Report

[Physics-Based Modeling of Programmable Photonic Circuits: From Waveguide Eigenmodes to the Limits of Phase-Only Calibration](report/Physics_Based_Modeling_of_Programmable_Photonic_Circuits__From_waveguide_Eigenmodes_to_the_Limits_of_Phase_Only_Calibration.pdf)

This project develops a physics-based modeling framework connecting classical electromagnetism to programmable optical transformations. Starting from Maxwell's equations, it progresses through dielectric interfaces, guided-wave eigenmodes, coupled-mode theory, Mach–Zehnder interferometers (MZIs), and phase-only calibration of nonideal two-port photonic circuits.

**Core notebook studies completed (December 2026).** Notebooks 01–13 form the complete learning and numerical investigation record. The final studies distinguish physical limitations on achievable transformations from numerical optimization errors.

### Research question

> How do geometry-dependent coupling errors, static phase-setting errors, and optical attenuation constrain the accuracy and compensability of a programmable photonic transformation?

The objective is not to develop a general-purpose full-wave electromagnetic simulator, but to establish and verify a connected hierarchy of analytical, numerical, and reduced-order models.

### Highlights

- **Physics-based coupling model:** finite-difference supermode splitting connects waveguide geometry to MZI switching sensitivity.
- **Reachability and optimization:** the investigated interior-target reachability boundaries produce a quartic infidelity profile (fitted exponents approximately 3.992).
- **Combined calibration limits:** analytical fidelity bounds were reproduced over 315 deterministic identity-target error configurations, with a maximum optimization error of $1.158\times10^{-12}$.

## Modeling Framework

```text
Maxwell's equations
        ↓
Dielectric interfaces and electromagnetic waves
        ↓
Interference and polarization
        ↓
Dielectric waveguide eigenmodes (finite differences)
        ↓
Supermode splitting and directional coupling
        ↓
MZI transfer matrices
        ↓
Programmable 2 × 2 optical transformations
        ↓
Phase-only calibration and physical fidelity bounds
```

Each stage follows a consistent methodology:

1. Define a physical question, governing equations, assumptions, and observables.
2. Establish analytical references, conservation laws, or limiting relationships.
3. Implement the minimum numerical model required to test the physical question.
4. Examine numerical convergence and agreement with independent formulations where available.
5. Interpret the numerical results and identify the limits of the model.

Reusable numerical tools are maintained in [`notebooks/src/`](notebooks/src/).

## Main Results

### 1. Waveguide eigenmodes and numerical convergence

[Notebook 09 — Guided Waves and Dielectric Waveguide Modes](notebooks/09_guided_waves_and_dielectric_waveguide_modes.ipynb)

A one-dimensional finite-difference eigenmode solver was developed for dielectric slab waveguides. For a transverse electric (TE) mode,

$$\frac{d^2\psi}{dx^2}+\left[k_0^2 n^2(x)-\beta^2\right]\psi=0.$$

The reference symmetric slab supports five guided TE modes under the selected parameters. Comparison with analytical slab dispersion relations verifies the calculated effective indices and mode profiles.

The investigated step-index discretization exhibits approximately first-order global convergence in effective index, despite the second-order central-difference operator in smooth regions. Modes near cutoff also exhibit greater sensitivity to the computational boundary.

![Guided TE mode profiles](figures/09_guided_waves_and_dielectric_waveguide_modes/case_01_Guided_TE_Mode_Profiles.png)

[Grid convergence study](figures/09_guided_waves_and_dielectric_waveguide_modes/case_02_Grid_Convergence_TE0_TE4.png)

### 2. Geometry-dependent directional coupling

[Notebook 10 — Directional Couplers and Coupled-Mode Theory](notebooks/10_directional_couplers_and_coupled_mode_theory.ipynb)

The slab eigenmode solver was extended to a symmetric, coupled-waveguide geometry. The effective coupling coefficient was extracted from the propagation-constant splitting of even and odd supermodes:

$$\kappa_{\mathrm{eff}}=\frac{|\beta_+-\beta_-|}{2}.$$

Over the investigated gap range, the coupling follows an approximately exponential dependence,

$$\kappa(g)\approx\kappa(g_0)e^{-\gamma(g-g_0)},\qquad\gamma_{\mathrm{fit}}=2.73806\;\mu\mathrm{m}^{-1}.$$

The fitted coefficient differs from the isolated fundamental-TE-mode evanescent decay coefficient by approximately 0.55%.

Analytical coupled-mode solutions, matrix exponentials, and numerical ODE integration were compared. Supermode field reconstruction and coupled-mode theory also agree within the selected two-mode representation. These comparisons establish consistency within the model, not independent full-vector validation.

![Spatial intensity evolution in a directional coupler](figures/10_directional_couplers_and_coupled_mode_theory/case_03_Spatial_Intensity_Evolution_in_a_Directional_Coupler.png)

[Gap-dependent coupling and evanescent decay](figures/10_directional_couplers_and_coupled_mode_theory/case_02_Evanescent_Decay_and_Gap_Dependent_Coupling.png)

### 3. MZI switching sensitivity

[Notebook 11 — Mach–Zehnder Interferometers](notebooks/11_mach_zehnder_interferometers.ipynb)

Geometry-dependent coupling coefficients were incorporated into a reduced-order MZI transfer matrix,

$$U_{\mathrm{MZI}}=C(\theta_2)P(\phi)C(\theta_1),\qquad\theta_j=\kappa(g_j)L_{\mathrm{DC}}.$$

The ideal lossless system reproduces analytical switching behavior and preserves optical power. For sufficiently small gap perturbations, the leading-order leakage depends on both the perturbation symmetry and the switching state.

| Gap perturbation | Switching state | Leading leakage scaling |
|---|---|---|
| Common-mode | Cross | $O(\delta g^2)$ |
| Differential-mode | Cross | $O(\delta g^4)$ |
| Differential-mode | Bar | $O(\delta g^2)$ |

For the investigated opposite gap shifts of $\pm0.05\,\mu\mathrm{m}$, the exponential coupling model predicts minimum leakage of approximately 0.02173% in the cross state and 4.5817% in the bar state.

This illustrates how symmetry-induced cancellation can produce different sensitivity orders and how coupling-angle errors can impose residual leakage that phase tuning alone cannot eliminate.

![Phase calibration and residual leakage](figures/11_mach_zehnder_interferometers/case3_phase_calibration_leakage.png)

### 4. Transformation reachability and optical attenuation

[Notebook 12 — Programmable Photonic Transformations](notebooks/12_programmable_photonic_transformations.ipynb)

Input and output phase shifters extend the MZI to a programmable two-port transformation. With ideal 50:50 couplers, arbitrary $2\times2$ unitary targets can be implemented up to a global phase.

For nonideal couplers with $0\leq\theta_1,\theta_2\leq\pi/2$, phase control restricts the achievable mixing ratio to

$$\cos^2(\theta_1+\theta_2)\leq |U_{11}|^2\leq \cos^2(\theta_1-\theta_2).$$

Transformation accuracy and optical transmission are evaluated separately:

$$F_{\mathrm{shape}}=\frac{|\operatorname{Tr}(U_t^\dagger U)|^2}{2\operatorname{Tr}(U^\dagger U)},\qquad T_{\mathrm{avg}}=\frac{\operatorname{Tr}(U^\dagger U)}{2},$$

where $U_t$ is a unitary target and $U\neq0$. For a target mixing ratio $p_t$ and an achievable mixing ratio $p$, optimized phase alignment in the lossless model gives

$$F_{\max}(p)=\left[\sqrt{p_tp}+\sqrt{(1-p_t)(1-p)}\right]^2.$$

| Arm power transmission $(\eta_1,\eta_2)$ | Maximum shape fidelity with ideal couplers | Average transmission |
|---|---:|---:|
| Uniform $(0.65,0.65)$ | 1.000000 | 0.65 |
| Differential $(0.90,0.40)$ | 0.961538 | 0.65 |

The results distinguish transformability, fidelity, and optical throughput. A lossless circuit is not necessarily universally programmable, and equal average transmission does not guarantee equal transformation fidelity.

![Target-dependent maximum achievable fidelity](figures/12_programmable_photonic_transformations/case2_target_dependent_maximum_achievable_fidelity.png)

### 5. Phase-only calibration and physical fidelity limits

[Notebook 13 — Calibration and Robustness](notebooks/13_calibration_and_robustness.ipynb)

The final study investigates model-based phase calibration under simultaneous coupling errors, static phase offsets, and arm-dependent attenuation. The circuit model is

$$U=D_{\mathrm{out}}(\alpha)C(\theta_2)P(\phi)LC(\theta_1)D_{\mathrm{in}}(\beta),\qquad 
L=\begin{bmatrix}\sqrt{\eta_1} & 0 \\
0 & \sqrt{\eta_2}\end{bmatrix}.$$

With independent unrestricted phase control, the combined maximum shape fidelity for the specified model and a nonzero transmission matrix is

$$F_{\max}^{\mathrm{combined}}= F_{\max}^{\mathrm{coupling}}F_{\mathrm{loss}},\qquad F_{\mathrm{loss}}=\frac{(\sqrt{\eta_1}+\sqrt{\eta_2})^2}{2(\eta_1+\eta_2)}.$$

The residual infidelity is decomposed into a physical lower bound and the numerical optimization gap:

$$J_{\mathrm{obtained}}=J_{\min}+\left(J_{\mathrm{obtained}}-J_{\min}\right),\qquad J=1-F_{\mathrm{shape}}.$$

**Numerical optimization and reachability boundaries.** In the static phase-offset study, BFGS with gradient tolerance $10^{-6}$ met the $10^{-10}$ objective accuracy criterion for all 100 randomized initial conditions, with maximum error $1.865\times10^{-12}$. A tighter gradient tolerance of $10^{-8}$ met the accuracy criterion in all trials, but the optimizer reported successful termination in only 13% of trials.

At the investigated interior-target reachability boundaries ($0<p_t<1$), the phase-optimized infidelity profile exhibits quartic behavior,

$$
J_{\mathrm{profile}} = O((\Delta\phi)^4),
$$

with fitted power-law exponents of approximately 3.992 for both common-mode and differential-mode coupling perturbations. Each 102-point boundary sweep met the specified accuracy in 101 cases; the exception occurred at the critical point, despite successful optimizer termination. This identifies a connection between physical reachability constraints and the local optimization landscape.

![Calibration near reachability boundaries](figures/13_calibration_and_robustness/case2_calibration_near_reachability_boundaries.png)

**Combined calibration limits.** A deterministic grid of 315 differential-gap and differential-attenuation configurations for the identity target reproduces the corresponding analytical bounds:

| Verification metric | Result |
|---|---:|
| Maximum physical infidelity $J_{\min}$ | 0.242633 |
| Maximum optimization error | $1.158\times10^{-12}$ |
| Maximum average-transmission error | $4.441\times10^{-16}$ |
| Algorithmic termination success rate | 100% |
| Accuracy criterion satisfied | 315/315 |

![Combined calibration limits](figures/13_calibration_and_robustness/case4_combined_calibration_limits.png)

These results characterize deterministic sensitivity and compensability within a specified reduced-order circuit model. They are not predictions of statistical fabrication yield or experimental calibration accuracy.

**Overall conclusion:** Calibration accuracy and physical compensability are distinct. Improving numerical optimization cannot remove restrictions imposed by coupling-induced reachability or unequal singular values. Robust transformations therefore require both reliable calibration and physically robust circuit architectures.

## Notebook Index

| Notebook | Focus |
|---|---|
| [01](notebooks/01_electrostatic_force_and_electric_field.ipynb) | Electrostatic force and electric field |
| [02](notebooks/02_electric_potential_and_electrostatic_energy.ipynb) | Electric potential and electrostatic energy |
| [03](notebooks/03_conductors_currents_and_dielectrics.ipynb) | Conductors, currents, and dielectrics |
| [04](notebooks/04_magnetostatic_fields_and_current_sources.ipynb) | Magnetostatic fields and current sources |
| [05](notebooks/05_magnetic_forces_and_magnetic_materials.ipynb) | Magnetic forces and magnetic materials |
| [06](notebooks/06_maxwell_equations_and_electromagnetic_induction.ipynb) | Maxwell's equations and electromagnetic induction |
| [07](notebooks/07_electromagnetic_waves_and_dielectric_interfaces.ipynb) | Electromagnetic waves and dielectric interfaces |
| [08](notebooks/08_wave_superposition_polarization_and_interference.ipynb) | Wave superposition, polarization, and interference |
| [09](notebooks/09_guided_waves_and_dielectric_waveguide_modes.ipynb) | Guided waves and dielectric waveguide modes |
| [10](notebooks/10_directional_couplers_and_coupled_mode_theory.ipynb) | Directional couplers and coupled-mode theory |
| [11](notebooks/11_mach_zehnder_interferometers.ipynb) | Mach–Zehnder interferometers |
| [12](notebooks/12_programmable_photonic_transformations.ipynb) | Programmable photonic transformations |
| [13](notebooks/13_calibration_and_robustness.ipynb) | Calibration and robustness |

## Verification and Reproducibility

The project uses analytical references, conservation laws, grid and domain convergence, boundary-case checks, and comparisons between numerical formulations. Automated tests cover electromagnetic models, verification utilities, waveguide eigenmodes, coupled-mode propagation, MZI synthesis, reachability, attenuation, transmission, and calibration.

**84 automated tests passed** with Python 3.14.3 at the verification baseline [`22551bd`](https://github.com/hyerim1212/maxwell-to-programmable-photonics/commit/22551bd910f63ee4c03d47e103c96ab69e6294ee). Notebooks 09–13 were also executed successfully in a previous end-to-end review of their code-bearing cells.

Historical notebooks are preserved as records of the learning process. Known calculation, visualization, and derivation issues and their corrections are documented in [`docs/errata.md`](docs/errata.md). Historical outputs and figures have not all been replaced. The reusable Python modules were corrected and separately reverified where indicated in the errata.

Passing tests or obtaining agreement to machine precision does not constitute physical or experimental validation.

## Repository Structure

```text
.
├── report/          # Final technical report
├── notebooks/       # Notebook 01–13
│   └── src/         # Reusable electromagnetic and photonic models
├── figures/         # Exported numerical results
├── tests/           # Automated regression tests
├── docs/            # Errata and supporting documents
├── references/      # Textbooks and research articles
├── daily_logs/      # Project development record
├── requirements.txt
└── README.md
```

## Installation and Execution

**Environment tested:** Python 3.14.3.

Direct dependencies and their tested versions are specified
in `requirements.txt`. Transitive dependencies are not
fully locked.

```bash
git clone https://github.com/hyerim1212/maxwell-to-programmable-photonics.git
cd maxwell-to-programmable-photonics
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Then install dependencies, run the tests, and launch Jupyter:

```bash
python -m pip install -r requirements.txt
python -m pytest tests/ -q
jupyter lab
```

## Scope and Limitations

- The waveguide model is one-dimensional and scalar/TE, with linear, isotropic dielectric media and monochromatic excitation. It is not a full-vector 2D or 3D electromagnetic solver.
- The device and circuit models use a coherent two-mode transfer-matrix representation. Reflection, radiation, parasitic coupling, and higher-order modes are not explicitly modeled.
- Geometry perturbations and arm attenuation are prescribed, rather than inferred from experimentally characterized devices. The attenuation matrix does not model distributed or wavelength-dependent losses.
- Phase controls are assumed to be independent and continuous over a full period; component parameters and static phase offsets are known. Thermal crosstalk, temporal drift, finite phase resolution, and measurement-based calibration are outside the model.
- Parameter sweeps are deterministic. Randomized optimizer initial conditions do not establish statistical fabrication robustness.
- Independent full-vector simulations, experimental validation, and large-scale programmable photonic mesh simulations have not been performed.

The next research directions are independent electromagnetic validation, fabrication-aware sensitivity analysis, measurement-based calibration, and the extension of component-level robustness to larger photonic circuits. These are future directions, not completed results.

## References

See [`references/README.md`](references/README.md) for the complete reference record.

- Griffiths, *Introduction to Electrodynamics*.
- Hecht, *Optics*.
- Pollock and Lipson, *Integrated Photonics*.
- Chrostowski and Hochberg, *Silicon Photonics Design: From Devices to Systems*.
- Han et al., “Large-scale silicon photonic switches with movable directional couplers,” *Optica* (2015).

## License

This repository is publicly available as an academic
portfolio and a record of independent computational studies.

No open-source license has been granted.
Please contact the author regarding reuse or redistribution.

