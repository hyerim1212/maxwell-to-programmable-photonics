"""Generate report figures for Maxwell to Programmable Photonics.

Place this file in ``figures/figure for report/`` and run it from there
or from the repository root. It reuses notebooks/src and the numerical
parameters of notebooks 09--13; only the report layouts are new.

    python "figures/figure for report/make_report_figures.py"

Optional: --repo PATH --output PATH --figures 1 2 3 4 5 6
"""

import argparse
import sys
from pathlib import Path


def find_repo():
    for path in (Path(__file__).resolve().parent, *Path(__file__).resolve().parents,
                 Path.cwd(), *Path.cwd().parents):
        if (path / "notebooks" / "src" / "waveguide.py").is_file():
            return path
    raise SystemExit("Repository not found. Supply --repo PATH.")


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--repo", type=Path)
parser.add_argument("--output", type=Path)
parser.add_argument("--figures", type=int, nargs="+", choices=range(1, 7),
                    default=list(range(1, 7)))
args = parser.parse_args()
repo = args.repo.resolve() if args.repo else find_repo()
output = args.output.resolve() if args.output else repo / "figures" / "figure for report"
output.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(repo / "notebooks"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import Rectangle
import numpy as np
from scipy.optimize import brentq, minimize
from src.verification import relative_error, absolute_error, is_within_tolerance
from src.waveguide import (create_uniform_grid, slab_index_profile,
                           second_derivative_matrix, slab_waveguide_operator,
                           solve_eigenmodes, select_guided_modes)
from src.coupler import double_slab_cell_average
from src.mzi import mzi_matrix
from src.programmable import (programmable_matrix, synthesize_phases_new,
                              shape_fidelity, average_transmission)

# Same colour semantics as notebooks 09--13.
COLORS = {"numerical": "#1F5A94", "numerical_alt": "#4C78A8",
          "analytical": "#D97706", "approximation": "#2E7D32",
          "error": "#7E57C2", "error_alt": "#B07AA1",
          "reference": "#6B7280", "reference_alt": "#9CA3AF"}

# Report-scale dimensions in inches; figures 1, 2, 4--6 span two columns.
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8,
                     "axes.labelsize": 8, "axes.titlesize": 8,
                     "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
                     "legend.fontsize": 7, "axes.linewidth": 0.7,
                     "lines.linewidth": 1.4, "pdf.fonttype": 42,
                     "ps.fonttype": 42, "savefig.facecolor": "white"})


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(output / f"{name}.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {name}.pdf and .png", flush=True)


def panel(ax, letter, title=None):
    ax.set_title(f"({letter})" + (f"  {title}" if title else ""), loc="left", fontweight="bold")


def grid(ax, **kwargs):
    ax.grid(True, alpha=0.22, linewidth=0.5, **kwargs)


# Shared physical parameters from notebooks 11--13 (unchanged).
g0 = 0.5
kappa0 = 0.088084729155
gamma = 2.738058478476613
L_DC = np.pi / (4 * kappa0)
optimizer_gtol = 1e-6
optimization_tolerance = 1e-10


def theta_from_gap(g):
    kappa = kappa0 * np.exp(-gamma * (g - g0))
    return kappa * L_DC


def maximum_shape_fidelity(p_target, p_min, p_max):
    p_best = np.clip(p_target, p_min, p_max)
    return (np.sqrt(p_target * p_best) + np.sqrt((1 - p_target) * (1 - p_best)))**2


def objective(phases, U_target, phase_offsets, theta1, theta2, eta1, eta2):
    actual_phases = np.asarray(phases) + np.asarray(phase_offsets)
    U = programmable_matrix(*actual_phases, theta1=theta1, theta2=theta2,
                            eta1=eta1, eta2=eta2)
    return 1 - shape_fidelity(U, U_target)


def target_unitary_from_mixing_ratio(p_target):
    if not 0 <= p_target <= 1:
        raise ValueError("p_target must be within [0, 1].")
    return np.array([[np.sqrt(p_target), np.sqrt(1-p_target)*np.exp(1j*np.pi/3)],
                     [np.sqrt(1-p_target)*np.exp(1j*np.pi/4),
                      -np.sqrt(p_target)*np.exp(1j*7*np.pi/12)]], dtype=complex)


def figure1():
    """New schematic only; distances and schematic field are not to scale."""
    fig, axes = plt.subplots(2, 2, figsize=(7.05, 4.25), layout="constrained")
    blue, orange = COLORS["numerical"], COLORS["analytical"]
    for ax in axes.flat:
        ax.set(xlim=(0, 10), ylim=(0, 6))
        ax.axis("off")

    ax = axes[0, 0]
    panel(ax, "a", "Dielectric slab and guided field")
    ax.add_patch(Rectangle((0.6, 0.6), 8.8, 4.6, facecolor="#E8F0F5", edgecolor="none"))
    ax.add_patch(Rectangle((3.25, 0.6), 3.5, 4.6, facecolor="#BDD5E4", edgecolor="none"))
    ax.text(1.9, 4.75, r"$n_{\rm clad}$", ha="center")
    ax.text(5.0, 4.75, r"$n_{\rm core}$", ha="center")
    ax.text(8.1, 4.75, r"$n_{\rm clad}$", ha="center")
    # Schematic only: smooth confined transverse amplitude with evanescent tails.
    x = np.linspace(0.9, 9.1, 400)
    q = np.abs(x - 5.0)
    field = np.where(q <= 1.75, np.cos(0.65*q),
                     np.cos(0.65*1.75)*np.exp(-1.7*(q-1.75)))
    ax.plot(x, 1.1 + 2.7*field, color=blue, lw=1.8)
    ax.annotate("", (6.75, 0.85), (3.25, 0.85), arrowprops={"arrowstyle":"<->", "lw":0.8})
    ax.text(5, 0.2, r"core width $h$", ha="center")
    ax.text(5, 3.98, r"$E_y(x)$", color=blue, ha="center")
    ax.text(8.85, 1.15, r"$x$", ha="right")

    ax = axes[0, 1]
    panel(ax, "b", "Directional coupler")
    ax.add_patch(Rectangle((0.9, 3.7), 8.1, 0.7, facecolor="#BDD5E4", edgecolor=blue, lw=0.7))
    ax.add_patch(Rectangle((0.9, 1.6), 8.1, 0.7, facecolor="#BDD5E4", edgecolor=blue, lw=0.7))
    ax.annotate("", (4.0, 3.7), (4.0, 2.3), arrowprops={"arrowstyle":"<->", "lw":0.9})
    ax.text(3.7, 3, r"$g$", ha="right", va="center")
    ax.annotate("", (6.3, 3.7), (6.3, 2.3), arrowprops={"arrowstyle":"<->", "color":orange, "lw":1.2})
    ax.text(6.6, 3, r"$\kappa(g)$", color=orange, va="center")
    ax.annotate("", (9, 5), (0.9, 5), arrowprops={"arrowstyle":"<->", "lw":0.9})
    ax.text(5, 5.25, r"$L_{\rm DC}$", ha="center")
    ax.text(5, 0.68, r"$\kappa=|\beta_+-\beta_-|/2$", ha="center")
    ax.annotate("", (9.0, 1.02), (8.0, 1.02), arrowprops={"arrowstyle":"->", "lw":0.8})
    ax.text(9.15, 1.02, r"$z$", va="center")

    ax = axes[1, 0]
    panel(ax, "c", "Nonideal programmable MZI")
    ys = (4.0, 1.9)
    for y in ys:
        ax.plot([0.25, 9.75], [y, y], color=blue, lw=1.3, zorder=1)
    for x0, label in ((1.8, r"$C(\theta_1)$"), (7.2, r"$C(\theta_2)$")):
        ax.add_patch(Rectangle((x0, 1.45), 1.2, 3, facecolor="#D9E8F1", edgecolor=blue, lw=0.8, zorder=2))
        ax.text(x0+0.6, 2.95, label, ha="center", va="center", fontsize=7.5, zorder=3)
    for x0, y, label in ((0.65, ys[1], r"$\beta$"), (5.65, ys[1], r"$\phi$"), (8.8,ys[1],r"$\alpha$")):
        ax.add_patch(Rectangle((x0, y-0.24), 0.64, 0.48, facecolor="#F6D7AD", edgecolor=orange, lw=0.7, zorder=2))
        ax.text(x0+0.32, y-0.45, label, ha="center", va="top")
    for y, label in zip(ys, (r"$\sqrt{\eta_1}$", r"$\sqrt{\eta_2}$")):
        ax.add_patch(Rectangle((4.1,y-0.23), 0.8, 0.46, facecolor="#E5E7EB", edgecolor=COLORS["reference"], lw=0.7,zorder=2))
        ax.text(4.5, y+0.4, label, ha="center")
    ax.text(0.25, 4.42, "Input", ha="left", fontsize=7)
    ax.text(9.75, 4.42, "Output", ha="right", fontsize=7)
    ax.text(5, 0.35, r"$U=D_{\rm out} C_2 P L C_1 D_{\rm in}$", ha="center", fontsize=7.5)

    ax = axes[1, 1]
    panel(ax, "d", "Phase-only calibration")
    boxes = [(0.35, 3.1, 3.7, 1.2, "Target transformation\n"+r"$U_t$"),
             (5.95, 3.1, 3.7, 1.2, "Circuit transformation\n"+r"$U(\alpha,\phi,\beta)$"),
             (2.6, 0.85, 4.8, 1.15, "Optimize phases\n"+r"$\min\,J=1-F_{\rm shape}$")]
    for x0, y0, w, h, label in boxes:
        ax.add_patch(Rectangle((x0,y0),w,h,facecolor="#E8F0F5",edgecolor=blue,lw=0.7))
        ax.text(x0+w/2,y0+h/2,label,ha="center",va="center",fontsize=7.5)
    ax.annotate("", (4.05, 2.0), (2.2,3.1), arrowprops={"arrowstyle":"->", "lw":0.9})
    ax.annotate("", (5.95, 2.0), (7.8,3.1), arrowprops={"arrowstyle":"->", "lw":0.9})
    ax.annotate("", (9.25, 3.1), (7.4,1.4), arrowprops={"arrowstyle":"->", "lw":0.9,"color":orange,"connectionstyle":"arc3,rad=-0.22"})
    ax.text(5, 5.15, "Fixed coupling and attenuation; tunable phases", ha="center", fontsize=7)
    save(fig, "fig01_modeling_framework")


def slab_modes(half_domain, delta, core_width=4.0):
    # Notebook 09: same nominal spacing and step-index assignment.
    x = create_uniform_grid(half_domain, delta)
    D = second_derivative_matrix(len(x)-2, delta)
    n = slab_index_profile(x, core_width, 1.5, 1.0)
    A = slab_waveguide_operator(D, n[1:-1], 2.0)
    eigenvalues, eigenvectors = solve_eigenmodes(A)
    _, vectors, neff = select_guided_modes(eigenvalues, eigenvectors, 2.0, 1.5, 1.0)
    return x, vectors, neff


def figure2():
    # Notebook 09: Case 1 (L=6, dx=.1) and Case 2 convergence.
    x, vectors, neff = slab_modes(6.0, 0.1)
    assert len(neff) == 5
    k_0 = np.pi
    h = 4.0

    def TE_even(neff):
        beta = k_0 * neff
        kappa = np.sqrt(k_0**2 * 1.5**2 - beta**2)
        gamma_local = np.sqrt(beta**2 - k_0**2)
        return np.tan(kappa*h/2) - gamma_local/kappa

    def TE_odd(neff):
        beta = k_0 * neff
        kappa = np.sqrt(k_0**2 * 1.5**2 - beta**2)
        gamma_local = np.sqrt(beta**2 - k_0**2)
        return np.tan(kappa*h/2) + kappa/gamma_local

    analytic_neff = np.array([brentq(TE_even, 1.483, 1.484),
                              brentq(TE_odd, 1.435, 1.436),
                              brentq(TE_even, 1.351, 1.352),
                              brentq(TE_odd, 1.228, 1.229),
                              brentq(TE_even, 1.067, 1.068)])
    delta_x = np.array([0.2, 0.1, 0.05, 0.025, 0.0125])
    modes = np.asarray([slab_modes(6.0, delta)[2] for delta in delta_x])
    errors = relative_error(modes, analytic_neff)
    e0, e4 = errors[:, 0], errors[:, 4]
    c1, c2 = e0[-1]/delta_x[-1], e0[-1]/delta_x[-1]**2
    fig, axes = plt.subplots(1, 2, figsize=(7.05, 3.05), layout="constrained")
    ax = axes[0]
    ax.axvspan(-2, 2, color=COLORS["reference_alt"], alpha=0.15)
    for order, color in ((0, COLORS["numerical"]), (4, COLORS["numerical_alt"])):
        field = np.zeros_like(x)
        field[1:-1] = vectors[:, order]
        field /= np.max(np.abs(field))
        ax.plot(x, field, color=color, linestyle="-" if order == 0 else "--",
                label=rf"TE$_{order}$, $n_{{\rm eff}}={neff[order]:.6f}$")
    panel(ax,"a","Representative TE modes")
    ax.set(xlabel=r"$x$ ($\mu$m)", ylabel="Normalized field amplitude", ylim=(-1.14,1.14))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.23), frameon=False); grid(ax)
    ax = axes[1]
    ax.loglog(delta_x,e0,"o-",color=COLORS["error"],label=r"TE$_0$",ms=3.5)
    ax.loglog(delta_x,e4,"o-",color=COLORS["error_alt"],label=r"TE$_4$",ms=3.5)
    ax.loglog(delta_x,c1*delta_x,":",color=COLORS["reference"],label=r"$O(\Delta x)$")
    ax.loglog(delta_x,c2*delta_x**2,":",color=COLORS["reference_alt"],label=r"$O(\Delta x^2)$")
    panel(ax,"b","Grid convergence")
    ax.set(xlabel=r"$\Delta x$ ($\mu$m)", ylabel=r"Relative error in $n_{\rm eff}$")
    ax.legend(); grid(ax)
    print("Fig. 2 n_eff:", neff)
    save(fig,"fig02_waveguide_modes_and_convergence")


def figure3():
    # Notebook 10: Case 2, cell-averaged permittivity profiles.
    wavelength, width, n_core, n_clad = 2.0, 0.8, 1.5, 1.0
    k_0 = 2*np.pi/wavelength
    x = create_uniform_grid(6.0, 0.02)
    dx = x[1]-x[0]
    D = second_derivative_matrix(len(x)-2, dx)

    def guided(n):
        values, vectors = solve_eigenmodes(slab_waveguide_operator(D,n[1:-1],wavelength))
        return select_guided_modes(values,vectors,wavelength,n_core,n_clad)[2]

    gaps = np.array([0.2, 0.35, 0.5, 0.75, 1.0])
    kappas = []
    for gap in gaps:
        n, _ = double_slab_cell_average(x, width, gap, n_core, n_clad)
        neff = guided(n)
        assert len(neff)==2
        kappas.append(k_0*abs(neff[0]-neff[1])/2)
    log_kappa = np.log(kappas)
    slope, intercept = np.polyfit(gaps,log_kappa,1)
    gamma_fit = -slope
    # Single-slab cell averaging, exactly as Notebook 10 Case 2.
    overlap = np.maximum(0.0, np.minimum(x+dx/2,width/2)-np.maximum(x-dx/2,-width/2))
    n = np.sqrt(n_clad**2 + (overlap/dx)*(n_core**2-n_clad**2))
    neff = guided(n)
    assert len(neff)==1
    gamma_isolated = k_0*np.sqrt(neff[0]**2-n_clad**2)
    g_plot = np.linspace(gaps.min(),gaps.max(),200)
    log_ref = log_kappa[np.argmin(abs(gaps-0.5))]
    fig, ax = plt.subplots(figsize=(3.45,2.6), layout="constrained")
    ax.scatter(gaps,log_kappa,s=22,color=COLORS["numerical"],label="FDM data",zorder=3)
    ax.plot(g_plot,intercept-gamma_fit*g_plot,color=COLORS["analytical"],
            label=rf"Fit: $\gamma={gamma_fit:.4f}$")
    ax.plot(g_plot,log_ref-gamma_isolated*(g_plot-0.5),"--",color=COLORS["approximation"],
            label=rf"Isolated TE$_0$: $\gamma={gamma_isolated:.4f}$")
    ax.set(xlabel=r"Gap $g$ ($\mu$m)", ylabel=r"$\ln[\kappa_{\rm eff}/(1\,\mu\mathrm{m}^{-1})]$")
    ax.legend(); grid(ax)
    print(f"Fig. 3 decay coefficients: fit={gamma_fit:.8f}, isolated={gamma_isolated:.8f}")
    save(fig,"fig03_geometry_dependent_coupling")


def figure4():
    # Notebook 11: Case 3. Opposite gap shifts +/- 0.05 um.
    theta1, theta2 = theta_from_gap(g0+0.05), theta_from_gap(g0-0.05)
    phi = np.linspace(0,2*np.pi,361)
    a_in = np.array([1,0],dtype=complex)
    power = np.asarray([np.abs(mzi_matrix(theta1,theta2,p) @ a_in)**2 for p in phi])
    phi_deg = np.rad2deg(phi)
    fig, axes = plt.subplots(1,2,figsize=(7.05,2.65),layout="constrained")
    ax = axes[0]
    for i,label,color in ((0,"Cross-state",COLORS["numerical"]),(1,"Bar-state",COLORS["analytical"])):
        ax.semilogy(phi_deg,power[:,i],label=label,color=color)
        j=np.argmin(power[:,i])
        ax.scatter(phi_deg[j],power[j,i],color=color,s=20,zorder=5)
    panel(ax,"a","Geometry-induced leakage")
    ax.set(xlabel=r"Command phase $\phi$ (degrees)",ylabel="Normalized leakage power",xticks=np.arange(0,361,60))
    ax.legend(loc="lower center"); grid(ax,which="both")
    # Notebook 12: Case 2. Same target grid and gap configurations.
    ax = axes[1]
    target_ratio=np.linspace(0,1,1001)
    for name,(g1,g2),color,style in (("Common-mode",(g0+0.05,g0+0.05),COLORS["analytical"],"-"),
             ("Differential-mode",(g0+0.05,g0-0.05),COLORS["approximation"],"--"),
             ("Ideal",(g0,g0),COLORS["numerical"],":")):
        t1,t2=theta_from_gap(g1),theta_from_gap(g2)
        p_min,p_max=np.cos(t1+t2)**2,np.cos(t1-t2)**2
        ax.plot(target_ratio,maximum_shape_fidelity(target_ratio,p_min,p_max),color=color,ls=style,label=name)
    panel(ax,"b","Target-dependent reachability")
    ax.set(xlabel=r"Target mixing ratio $p_t$",ylabel=r"Maximum shape fidelity $F_{\max}$",xlim=(0,1))
    ax.legend(loc="lower center"); grid(ax)
    print("Fig. 4 minimum leakage (cross/bar):", power.min(axis=0))
    save(fig,"fig04_switching_and_reachability")


def boundary_sweep(p_target, differential):
    # Notebook 13: Case 2. Include exact analytical reachability boundary.
    target=target_unitary_from_mixing_ratio(p_target)
    phases=synthesize_phases_new(target)
    if differential:
        critical=np.arcsinh(2/np.pi*np.arccos(np.sqrt(p_target)))/gamma
    else:
        critical=np.log(np.pi/(2*np.arccos(np.sqrt(p_target))))/gamma
    gaps=np.sort(np.append(np.linspace(0,0.1,101),critical))
    offsets=np.zeros(3)
    records=[]
    for dg in gaps:
        theta1,theta2=theta_from_gap(g0+dg),theta_from_gap(g0-dg if differential else g0+dg)
        p_min,p_max=np.cos(theta1+theta2)**2,np.cos(theta1-theta2)**2
        J_min=1-maximum_shape_fidelity(p_target,p_min,p_max)
        parameters=(target,offsets,theta1,theta2,1.0,1.0)
        J_uncalibrated=objective(phases,*parameters)
        result=minimize(objective,x0=phases,args=parameters,method="BFGS",options={"gtol":optimizer_gtol})
        J_optimized=result.fun
        error=absolute_error(J_optimized,J_min)
        assert J_optimized>=J_min-optimization_tolerance
        records.append((J_uncalibrated,J_min,J_optimized,error))

    # Notebook 13: local phase profile at the interior-target boundary.
    t1,t2=theta_from_gap(g0+critical),theta_from_gap(g0-critical if differential else g0+critical)
    delta_phi=np.logspace(-2,-1,100)
    phase=np.pi+delta_phi if differential else delta_phi
    A,B=np.cos(t1)*np.cos(t2),np.sin(t1)*np.sin(t2)
    p=A**2+B**2-2*A*B*np.cos(phase)
    profile=1-maximum_shape_fidelity(p_target,p,p)
    slope,intercept=np.polyfit(np.log(delta_phi),np.log(profile),1)
    return gaps,critical,np.asarray(records),delta_phi,profile,slope,intercept


def figure5():
    fig,axes=plt.subplots(3,2,figsize=(7.05,6.2),sharex=False,sharey="row",layout="constrained")
    floor=np.finfo(float).eps
    for i,(name,p_target,differential) in enumerate((("Common-mode",0.05,False),("Differential-mode",0.95,True))):
        gaps,critical,results,dp,profile,slope,intercept=boundary_sweep(p_target,differential)
        uncal,J_min,J_opt,err=results.T
        ax=axes[0,i]
        ax.plot(gaps,uncal,color=COLORS["error"],label="Uncalibrated")
        ax.plot(gaps,J_min,color=COLORS["analytical"],label="Analytical minimum")
        ax.plot(gaps,J_opt,ls="none",marker="o",ms=2.5,markevery=4,color=COLORS["numerical"],label="Numerically calibrated")
        panel(ax,"ab"[i],name+rf" ($p_t={p_target}$)")
        ax=axes[1,i]
        ax.semilogy(gaps,np.maximum(err,floor),color=COLORS["numerical"],lw=0.9)
        ax.axhline(optimization_tolerance,color=COLORS["error"],ls="--",label="Accuracy criterion")
        panel(ax,"cd"[i],"Optimization error")
        ax.set_xlabel(r"Gap perturbation $\Delta g$ ($\mu$m)")
        for ax in axes[:2,i]:
            ax.axvline(critical,color=COLORS["reference"],ls=":",label="Reachability boundary")
            ax.set_xlim(0,0.1); grid(ax)
        axes[0,i].tick_params(labelbottom=False)
        ax=axes[2,i]
        ax.loglog(dp,profile,color=COLORS["numerical"],label="Local phase profile")
        ax.loglog(dp,np.exp(intercept)*dp**slope,"--",color=COLORS["analytical"],label=rf"Fit: exponent ${slope:.3f}$")
        panel(ax,"ef"[i],"Boundary phase profile")
        ax.set_xlabel(r"$|\Delta\phi|$ (rad)"); ax.legend(); grid(ax)
        print(f"Fig. 5 {name}: boundary={critical:.8f}, exponent={slope:.5f}, error <= tolerance: {np.sum(err<=optimization_tolerance)}/{len(err)}")
    axes[0,0].set_ylabel(r"Shape infidelity $1-F_{\rm shape}$")
    axes[1,0].set_ylabel(r"$|J_{\rm optimized}-J_{\min}|$")
    axes[2,0].set_ylabel(r"Profile infidelity $J_{\rm profile}$")
    axes[0,0].legend(loc="upper left",fontsize=6.5)
    axes[1,0].legend(loc="upper left",fontsize=6.5)
    save(fig,"fig05_calibration_near_reachability_boundaries")


def figure6():
    # Notebook 13: Case 4, same 315 identity-target grid points.
    target=np.eye(2,dtype=complex)
    ideal_phases=synthesize_phases_new(target)
    offsets=np.array([0.1,-0.2,0.3])
    eta_mean=0.65
    gaps=np.linspace(0,0.1,21)
    attenuations=np.linspace(0,0.35,15)
    physical=np.empty((len(attenuations),len(gaps)))
    errors=np.empty_like(physical)
    transmission_errors=np.empty_like(physical)
    success=np.empty_like(physical,dtype=bool)
    for j,dg in enumerate(gaps):
        t1,t2=theta_from_gap(g0+dg),theta_from_gap(g0-dg)
        J_coupling=np.sin(t1-t2)**2
        for i,de in enumerate(attenuations):
            eta1,eta2=eta_mean+de,eta_mean-de
            J_loss=(np.sqrt(eta1)-np.sqrt(eta2))**2/(2*(eta1+eta2))
            J_min=J_coupling+J_loss-J_coupling*J_loss
            params=(target,offsets,t1,t2,eta1,eta2)
            result=minimize(objective,x0=ideal_phases,args=params,method="BFGS",options={"gtol":optimizer_gtol})
            U=programmable_matrix(*(result.x+offsets),theta1=t1,theta2=t2,eta1=eta1,eta2=eta2)
            error=absolute_error(result.fun,J_min)
            transmission_error=absolute_error(average_transmission(U),eta_mean)
            assert result.fun>=J_min-optimization_tolerance
            assert transmission_error<=1e-12
            physical[i,j],errors[i,j],transmission_errors[i,j],success[i,j]=J_min,error,transmission_error,result.success
    floor=np.finfo(float).eps
    fig,axes=plt.subplots(1,2,figsize=(7.05,2.8),layout="constrained")
    im=axes[0].pcolormesh(gaps,attenuations,physical,shading="nearest",cmap="viridis")
    fig.colorbar(im,ax=axes[0],label=r"Minimum infidelity $J_{\min}$",pad=0.035)
    panel(axes[0],"a","Physical calibration limit")
    im=axes[1].pcolormesh(gaps,attenuations,np.maximum(errors,floor),shading="nearest",cmap="magma",
                          norm=LogNorm(vmin=floor,vmax=optimization_tolerance))
    fig.colorbar(im,ax=axes[1],label=r"$|J_{\rm optimized}-J_{\min}|$",pad=0.035)
    panel(axes[1],"b","Numerical optimization error")
    for ax in axes:
        ax.set(xlabel=r"Gap perturbation $\Delta g$ ($\mu$m)", ylabel=r"Attenuation imbalance $\Delta\eta$",
               xlim=(gaps.min(),gaps.max()),ylim=(attenuations.min(),attenuations.max()))
    print(f"Fig. 6: {physical.size} cases; max physical infidelity={physical.max():.6g}; max optimization error={errors.max():.3e}; max transmission error={transmission_errors.max():.3e}; termination success={success.mean():.1%}; accuracy={np.sum(errors<=optimization_tolerance)}/{errors.size}")
    save(fig,"fig06_combined_calibration_limits")


if __name__ == "__main__":
    functions = {1: figure1, 2: figure2, 3: figure3, 4: figure4, 5: figure5, 6: figure6}
    for number in args.figures:
        functions[number]()
