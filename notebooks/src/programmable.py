import numpy as np

from .mzi import (coupler_matrix,phase_matrix, mzi_matrix,)


def programmable_matrix(
    alpha,
    phi,
    beta,
    *,
    theta1=np.pi / 4,
    theta2=np.pi / 4,
    eta1=1.0,
    eta2=1.0,
):
    """Construct a programmable 2x2 optical transformation."""

    for eta in (eta1, eta2):
        if (
            not np.isscalar(eta)
            or not np.isrealobj(eta)
            or not np.isfinite(eta)
            or not (0 <= eta <= 1)
        ):
            raise ValueError(
                "Arm power transmission must be "
                "finite and within [0, 1]."
            )

    L = np.diag([
        np.sqrt(eta1),
        np.sqrt(eta2),
    ])

    return (
        phase_matrix(alpha)
        @ coupler_matrix(theta2)
        @ phase_matrix(phi)
        @ L
        @ coupler_matrix(theta1)
        @ phase_matrix(beta)
    )

def lossy_programmable_matrix(
    alpha, phi, beta, eta1, eta2
):
    return programmable_matrix(
        alpha,
        phi,
        beta,
        eta1=eta1,
        eta2=eta2,
    )

def synthesize_phases_new(U_target, tol=1e-12):
    ### Synthesize a unitary target up to global phase.
    U_target = np.asarray(U_target, dtype=complex)

    if U_target.shape != (2, 2):
        raise ValueError("Target must be a 2x2 matrix.")

    I = np.eye(2, dtype=complex)

    if (
        not np.all(np.isfinite(U_target))
        or not np.allclose(
            U_target.conj().T @ U_target,
            I,
            atol=tol,
            rtol=0,
        )
    ):
        raise ValueError("Target must be unitary.")

    if np.abs(U_target[0, 0]) < tol:
        # Off-diagonal transformation
        alpha = np.angle(
            U_target[1, 0] / U_target[0, 1]
        )
        phi = 0.0
        beta = 0.0

    elif np.abs(U_target[0, 1]) < tol:
        # Diagonal transformation
        alpha = np.angle(
            -U_target[1, 1] / U_target[0, 0]
        )
        phi = np.pi
        beta = 0.0

    else:
        # General transformation
        alpha = np.angle(
            U_target[1, 0] / U_target[0, 0]
        )
        beta = np.angle(
            U_target[0, 1] / U_target[0, 0]
        )
        phi = 2 * np.arctan2(
            np.abs(U_target[0, 0]),
            np.abs(U_target[0, 1]),
        )

    return alpha, phi, beta
    
def lossy_programmable_matrix(alpha, phi, beta, eta1, eta2):
   
    for eta in (eta1, eta2):
        if (
            not np.isscalar(eta)
            or not np.isrealobj(eta)
            or not np.isfinite(eta)
            or not (0 <= eta <= 1)
        ):
            raise ValueError(
                "Arm power transmission must be "
                "finite and within [0, 1]."
            )

    C = coupler_matrix(np.pi / 4)

    L = np.diag([
        np.sqrt(eta1),
        np.sqrt(eta2),
    ])

    return (phase_matrix(alpha) @ C @ phase_matrix(phi) @ L @ C @ phase_matrix(beta))

def shape_fidelity(U, U_target):
    U = np.asarray(U, dtype=complex)
    U_target = np.asarray(U_target, dtype=complex)

    if U.shape != U_target.shape:
        raise ValueError("Matrix shapes must match.")

    norm_U = np.linalg.norm(U, ord="fro")
    norm_target = np.linalg.norm(U_target, ord="fro")

    if norm_U == 0 or norm_target == 0:
        raise ValueError(
            "Shape fidelity is undefined for a zero matrix."
        )

    overlap = np.vdot(U_target, U)

    return float(
        np.abs(overlap)**2
        / (norm_target**2 * norm_U**2)
    )

def average_transmission(U):
    U = np.asarray(U, dtype=complex)

    return float(
        np.linalg.norm(U, ord="fro")**2
        / U.shape[1]
    )