import numpy as np

epsilon_0 = 8.8541878128e-12
K_e = 1.0 / (4.0 * np.pi * epsilon_0)

def electric_potential_point_charge(observation_point: np.ndarray, charge_position: np.ndarray, charge: float) -> float:
    displacement = observation_point - charge_position
    distance = np.linalg.norm(displacement)

    if np.isclose(distance, 0.0):
        raise ValueError("The electric potential is undefined at the charge position.")

    return K_e * charge / distance


def electric_potential_multiple_charges(observation_point: np.ndarray, charge_positions: np.ndarray, charges: np.ndarray) -> float:
    potential = 0.0

    observation_point = np.asarray(observation_point, dtype=float)
    charge_positions = np.asarray(charge_positions, dtype=float)
    charges = np.asarray(charges, dtype=float)
    
    if observation_point.ndim != 1 or charges.ndim != 1:
        raise ValueError("Invalid input dimensions.")
    
    if charge_positions.shape != (
        charges.size,
        observation_point.size
    ):
        raise ValueError(
            "Charge positions and charges must have compatible shapes."
        )

    for position, charge in zip(charge_positions, charges):
        potential += electric_potential_point_charge(observation_point, position, charge)

    return potential

def electrostatic_potential_energy(charge_positions: np.ndarray ,charges: np.ndarray):

    charge_positions = np.asarray(charge_positions, dtype=float)
    charges = np.asarray(charges, dtype=float)
    
    energy = 0
    number = len(charges)

    for i in range(number):
        for j in range(i+1, number):
            displacement = np.linalg.norm(charge_positions[i] - charge_positions[j])

            if np.isclose(displacement, 0.0):
                raise ValueError("Two point charges cannot occupy the same position.")
            
            e = K_e * charges[i] * charges[j] / displacement

            energy += e

    if (
        charge_positions.ndim != 2
        or charges.ndim != 1
        or len(charge_positions) != len(charges)
    ):
        raise ValueError(
            "Charge positions and charges must have compatible shapes."
        )

    return energy