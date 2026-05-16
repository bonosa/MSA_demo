"""
Sensor rig definition.

Defines a small mobile robot with one 3D lidar, one stereo camera, one IMU,
and two wheel encoders. Each sensor has a 6-DoF pose relative to base_link.

Frame convention (ROS REP-103): x-forward, y-left, z-up.
Quaternion ordering follows MSA's documentation: [qx, qy, qz, qw].
"""

from dataclasses import dataclass
from typing import List
import numpy as np


@dataclass
class SensorMount:
    name: str            # e.g. "front_3d_lidar"
    sensor_type: str     # "lidar", "camera", "imu", "wheel_encoder"
    parent: str          # always "base_link" in this demo
    # Pose: position (meters) + quaternion (xyzw order, MSA convention)
    xyz: np.ndarray
    qxyzw: np.ndarray


def _identity_q() -> np.ndarray:
    return np.array([0.0, 0.0, 0.0, 1.0])


def _yaw_q(yaw_rad: float) -> np.ndarray:
    """Quaternion for a yaw-only rotation, in [qx, qy, qz, qw] order."""
    half = yaw_rad / 2.0
    return np.array([0.0, 0.0, np.sin(half), np.cos(half)])


def default_rig() -> List[SensorMount]:
    """
    Returns the sensor rig used in this demo.

    Numbers chosen to be plausible for a small (~50cm) wheeled robot,
    with sensors raised on a sensor pod.
    """
    return [
        SensorMount(
            name="front_3d_lidar",
            sensor_type="lidar",
            parent="base_link",
            xyz=np.array([0.20, 0.00, 0.55]),
            qxyzw=_identity_q(),
        ),
        SensorMount(
            name="front_stereo_camera",
            sensor_type="camera",
            parent="base_link",
            # Camera tilted slightly down (pitch ~ -10 deg) — placeholder identity for demo
            xyz=np.array([0.25, 0.00, 0.42]),
            qxyzw=_identity_q(),
        ),
        SensorMount(
            name="chassis_imu",
            sensor_type="imu",
            parent="base_link",
            xyz=np.array([0.00, 0.00, 0.15]),
            qxyzw=_yaw_q(np.pi / 2),  # mounted 90 deg yawed — exercises non-identity case
        ),
        SensorMount(
            name="wheel_left",
            sensor_type="wheel_encoder",
            parent="base_link",
            xyz=np.array([0.00, 0.245, 0.05]),
            qxyzw=_identity_q(),
        ),
        SensorMount(
            name="wheel_right",
            sensor_type="wheel_encoder",
            parent="base_link",
            xyz=np.array([0.00, -0.245, 0.05]),
            qxyzw=_identity_q(),
        ),
    ]


# Wheel-encoder calibration parameters MSA emits alongside extrinsics
AXLE_TRACK_M = 0.490            # distance between left and right wheel contact points
LEFT_SPEED_GAIN = 0.0307        # meters per encoder tick (or per unit speed)
RIGHT_SPEED_GAIN = 0.0307
