"""
Writes a calibration-output YAML in MSA's documented format.

From MSA's "Calibration output" docs, the YAML contains:

  - 6-DoF extrinsics per sensor:
        parent: "base_link"
        child: "<sensor_name>"
        value: [x_m, y_m, z_m, qx, qy, qz, qw]

  - Wheel calibration:
        axle_track_m, left_speed_gain, right_speed_gain

Our demo writes the rig-defined extrinsics directly. A real calibration
would *recover* these from sensor data; here we just exercise the schema.
"""

from pathlib import Path
from typing import List
import yaml

from rig import SensorMount, AXLE_TRACK_M, LEFT_SPEED_GAIN, RIGHT_SPEED_GAIN


HEADER = """# Calibration Anywhere format demo
# Author: Saroj Bono — self-study project, not MSA-affiliated.
# Schema follows MSA's public docs at docs.mainstreetautonomy.com
# Position xyz in meters; quaternions in [qx, qy, qz, qw] order.
"""


def to_yaml_dict(sensors: List[SensorMount]) -> dict:
    """
    Build a dict mirroring MSA's documented extrinsics layout.
    """
    extrinsics = {}
    for s in sensors:
        x, y, z = (float(v) for v in s.xyz)
        qx, qy, qz, qw = (float(v) for v in s.qxyzw)
        extrinsics[s.name] = {
            "parent": s.parent,
            "child": s.name,
            "value": [x, y, z, qx, qy, qz, qw],
        }

    return {
        "extrinsics": extrinsics,
        "wheel_calibration": {
            "axle_track_m": AXLE_TRACK_M,
            "left_speed_gain": LEFT_SPEED_GAIN,
            "right_speed_gain": RIGHT_SPEED_GAIN,
        },
    }


def write_calibration(out_path: Path, sensors: List[SensorMount]) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = to_yaml_dict(sensors)
    with open(out_path, "w") as f:
        f.write(HEADER)
        yaml.safe_dump(data, f, sort_keys=False, default_flow_style=False)
    return out_path
