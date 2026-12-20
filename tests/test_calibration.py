import numpy as np
import pytest
from scipy.optimize import minimize

from src.mzi import mzi_matrix
from src.programmable import (
    programmable_matrix,
    synthesize_phases_new,
    shape_fidelity,
    average_transmission,
)


def target_from_mixing_ratio(p):
    return np.array([
        [np.sqrt(p), np.sqrt(1-p) * np.exp(1j*np.pi/3)],
        [np.sqrt(1-p) * np.exp(1j*np.pi/4),
         -np.sqrt(p) * np.exp(1j*7*np.pi/12)],
    ])


def test_static_phase_offset_compensation():
    target = target_from_mixing_ratio(0.5)
    offsets = np.array([0.1, -0.2, 0.3])

    ideal = np.asarray(synthesize_phases_new(target))
    commanded = ideal - offsets

    U = programmable_matrix(*(commanded + offsets))

    assert shape_fidelity(U, target) == pytest.approx(
        1, abs=1e-12, rel=0
    )


@pytest.mark.parametrize("p_t,theta1,theta2", [
    (0.05, 0.4, 0.5),
    (0.95, 0.5, 1.0),
    (0.50, 0.6, 0.8),
])
@pytest.mark.parametrize("eta1,eta2", [
    (0.65, 0.65),
    (0.90, 0.40),
    (1.00, 0.00),
])
def test_combined_fidelity_bound(
    p_t, theta1, theta2, eta1, eta2
):
    target = target_from_mixing_ratio(p_t)

    p_min = np.cos(theta1 + theta2)**2
    p_max = np.cos(theta1 - theta2)**2
    p = np.clip(p_t, p_min, p_max)

    F_coupling = (
        np.sqrt(p_t*p)
        + np.sqrt((1-p_t)*(1-p))
    )**2

    F_loss = (
        (np.sqrt(eta1) + np.sqrt(eta2))**2
        / (2*(eta1+eta2))
    )

    F_max = F_coupling * F_loss

    offsets = np.array([0.1, -0.2, 0.3])

    def matrix(phases):
        return programmable_matrix(
            *(phases + offsets),
            theta1=theta1,
            theta2=theta2,
            eta1=eta1,
            eta2=eta2,
        )

    def objective(phases):
        return 1 - shape_fidelity(
            matrix(phases), target
        )

    rng = np.random.default_rng(2026)

    starts = [
        np.asarray(synthesize_phases_new(target)),
        *rng.uniform(0, 2*np.pi, size=(4, 3))
    ]

    results = [
        minimize(
            objective,
            x0,
            method="BFGS",
            options={"gtol": 1e-7},
        )
        for x0 in starts
    ]

    best = min(results, key=lambda r: r.fun)
    U = matrix(best.x)

    assert shape_fidelity(U, target) == pytest.approx(
        F_max, abs=1e-8, rel=0
    )

    assert average_transmission(U) == pytest.approx(
        (eta1+eta2)/2, abs=1e-12, rel=0
    )


@pytest.mark.parametrize("p_t", [0.05, 0.95])
def test_reachability_boundary_quartic_profile(p_t):
    if p_t < 0.5:
        theta1 = theta2 = np.arccos(np.sqrt(p_t))/2
        phi_crit = 0.0

    else:
        dtheta = np.arccos(np.sqrt(p_t))

        theta1 = np.pi/4 + dtheta/2
        theta2 = np.pi/4 - dtheta/2
        phi_crit = np.pi

    dphi = np.logspace(-2, -1, 30)

    p = np.array([
        abs(
            mzi_matrix(
                theta1, theta2, phi_crit+h
            )[0, 0]
        )**2
        for h in dphi
    ])

    J_profile = np.sin(
        np.arccos(np.sqrt(p))
        - np.arccos(np.sqrt(p_t))
    )**2

    slope = np.polyfit(
        np.log(dphi),
        np.log(J_profile),
        1
    )[0]

    assert slope == pytest.approx(
        4.0, abs=0.05, rel=0
    )