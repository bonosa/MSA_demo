"""
Figure-8 trajectory generator.

MSA's documented capture procedure: two figure-8 movements with non-
overlapping circles, ~60 seconds, ~1m diameter circles, near tall structure.
This module generates the (time, x, y, yaw, v_left, v_right) trajectory.
"""

from dataclasses import dataclass
import numpy as np


@dataclass
class TrajectoryParams:
    duration_s: float = 60.0
    sample_rate_hz: float = 100.0
    circle_radius_m: float = 0.6
    speed_mps: float = 0.35       # parking-lot pace for a small robot
    axle_track_m: float = 0.490


def generate(params: TrajectoryParams = TrajectoryParams()):
    """
    Yields rows of (t_s, x_m, y_m, yaw_rad, omega_rps, v_left_mps, v_right_mps).

    The figure-8 is built from two circles tangent at the origin.
    Half the time is spent on the left circle, half on the right.
    """
    n = int(params.duration_s * params.sample_rate_hz)
    dt = 1.0 / params.sample_rate_hz

    r = params.circle_radius_m
    v = params.speed_mps
    omega = v / r  # angular velocity on each circle

    # Differential-drive wheel speeds for given v, omega
    v_left_circle_a = v - omega * (params.axle_track_m / 2.0)
    v_right_circle_a = v + omega * (params.axle_track_m / 2.0)
    # On the other circle the curvature flips sign
    v_left_circle_b = v + omega * (params.axle_track_m / 2.0)
    v_right_circle_b = v - omega * (params.axle_track_m / 2.0)

    half = n // 2

    rows = []
    yaw = 0.0
    x, y = 0.0, 0.0
    for i in range(n):
        t = i * dt
        if i < half:
            # Left circle (center at y = +r). Curvature positive.
            yaw_rate = omega
            v_l, v_r = v_left_circle_a, v_right_circle_a
        else:
            # Right circle (center at y = -r). Curvature negative.
            yaw_rate = -omega
            v_l, v_r = v_left_circle_b, v_right_circle_b

        yaw += yaw_rate * dt
        x += v * np.cos(yaw) * dt
        y += v * np.sin(yaw) * dt

        rows.append((t, x, y, yaw, yaw_rate, v_l, v_r))

    return rows
