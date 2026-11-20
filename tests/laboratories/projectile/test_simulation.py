
import pytest
from dataclasses import FrozenInstanceError

from labbench.core.constants.conventional import STANDARD_GRAVITY
from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.projectile.simulation import (
    ProjectileConfig,
    ProjectileSimulation,
)


def test_projectile_simulation_satisfies_protocol():
    simulation = ProjectileSimulation(
        ProjectileConfig(20.0, 45.0)
    )

    assert isinstance(simulation, Simulation)


def test_engine_executes_projectile_simulation():
    engine = SimulationEngine()

    simulation = ProjectileSimulation(
        ProjectileConfig(20.0, 45.0)
    )

    result = engine.run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.simulation_name == "Projectile Motion"

    assert result.outputs["horizontal_range"] == pytest.approx(40.78865)
    assert result.outputs["maximum_height"] == pytest.approx(10.19716)
    assert result.outputs["flight_time"] == pytest.approx(2.88419, abs=1e-5)


def test_projectile_config_uses_standard_gravity_by_default():
    config = ProjectileConfig(20.0, 45.0)

    assert config.gravity == STANDARD_GRAVITY


def test_projectile_config_is_immutable():
    config = ProjectileConfig(20.0, 45.0)

    with pytest.raises(FrozenInstanceError):
        config.initial_speed = 50.0


def test_projectile_inputs_are_read_only():
    simulation = ProjectileSimulation(
        ProjectileConfig(20.0, 45.0)
    )

    with pytest.raises(TypeError):
        simulation.inputs["initial_speed"] = 50.0


def test_projectile_trajectory_is_immutable():
    simulation = ProjectileSimulation(
        ProjectileConfig(20.0, 45.0)
    )

    result = SimulationEngine().run(simulation)
    trajectory = result.outputs["trajectory"]

    assert isinstance(trajectory, tuple)
    assert all(isinstance(point, tuple) for point in trajectory)


def test_invalid_projectile_configuration_is_rejected_at_creation():
    with pytest.raises(ValueError, match="Initial speed"):
        ProjectileConfig(-20.0, 45.0)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("initial_speed", -1.0),
        ("initial_speed", float("nan")),
        ("initial_speed", float("inf")),
        ("initial_speed", True),
        ("gravity", 0.0),
        ("gravity", -9.81),
        ("initial_height", -1.0),
        ("time_step", 0.0),
        ("time_step", -0.05),
        ("time_step", float("inf")),
        ("launch_angle_deg", float("nan")),
    ],
)
def test_projectile_config_rejects_invalid_values(field, value):
    parameters = {
        "initial_speed": 20.0,
        "launch_angle_deg": 45.0,
    }
    parameters[field] = value
    with pytest.raises(ValueError):
        ProjectileConfig(**parameters)


def test_projectile_config_accepts_negative_launch_angle():
    config = ProjectileConfig(20.0, -30.0)
    assert config.launch_angle_deg == -30.0
