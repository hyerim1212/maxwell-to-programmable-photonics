import numpy as np
import pytest

from src.magnetostatics import (
    circular_loop_points,
    magnetic_field_line_current,
)

from src.point_charge_electric_field import (
    electric_field_multiple_charges,
)

from src.electric_potential import (
    electric_potential_multiple_charges,
    electrostatic_potential_energy,
)


def test_circular_loop_segments():
    points = circular_loop_points(0.1, 30)

    assert len(points) - 1 == 30

    np.testing.assert_allclose(
        points[0], points[-1], atol=1e-12
    )


@pytest.mark.parametrize("z", [0.0, 0.25, 0.5, 1.0])
def test_line_current_singularity(z):
    wire = np.array([
        [0, 0, 0],
        [0, 0, 1],
    ])

    with pytest.raises(ValueError):
        magnetic_field_line_current(
            [0, 0, z], wire, 1.0
        )


@pytest.mark.parametrize("function", [
    electric_field_multiple_charges,
    electric_potential_multiple_charges,
])
def test_charge_count_mismatch(function):
    with pytest.raises(ValueError):
        function(
            [2, 0],
            [[0, 0], [1, 0]],
            [1e-9],
        )


def test_potential_energy_charge_count_mismatch():
    with pytest.raises(ValueError):
        electrostatic_potential_energy(
            [[0, 0], [1, 0]],
            [1e-9],
        )