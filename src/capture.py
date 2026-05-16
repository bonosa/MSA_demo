"""
Writes simulated capture data in MSA's documented formats.

From MSA's "Capturing data" docs:

  IMU CSV header:
    send_time_s, time_s, ax_mpss, ay_mpss, az_mpss, gx_rps, gy_rps, gz_rps

  Wheel-encoder CSV header:
    send_time_s, time_s, wheel_left_mps, wheel_right_mps

  Lidar: raw UDP packets in .pcap (stubbed here — see notes in README).
  Camera: JPEGs named by exposure timestamp (stubbed here).
"""

import csv
import os
from pathlib import Path
import numpy as np


GRAVITY = 9.80665  # m/s^2


def write_imu_csv(out_dir: Path, trajectory_rows, sensor_name: str = "main_imu"):
    """
    Synthesizes IMU samples from the trajectory and writes MSA-format CSV.

    Linear acceleration: only z (gravity) plus tangential accel along robot x.
    Angular rate: yaw rate around z.
    """
    path = out_dir / f"{sensor_name}.csv"
    rows = []

    prev_v = 0.0
    for i, (t, x, y, yaw, omega, v_l, v_r) in enumerate(trajectory_rows):
        v = 0.5 * (v_l + v_r)
        if i == 0:
            ax = 0.0
        else:
            dt = t - trajectory_rows[i - 1][0]
            ax = (v - prev_v) / dt if dt > 0 else 0.0
        prev_v = v

        # send_time = time + small constant jitter to imitate a real bag
        send_time = t + 0.001
        # Robot body frame: x-forward, y-left, z-up
        ax_mpss = ax
        ay_mpss = 0.0
        az_mpss = GRAVITY    # at rest the IMU reads +g on z-axis
        gx_rps = 0.0
        gy_rps = 0.0
        gz_rps = omega

        rows.append([
            f"{send_time:.6f}",
            f"{t:.6f}",
            f"{ax_mpss:.6f}",
            f"{ay_mpss:.6f}",
            f"{az_mpss:.6f}",
            f"{gx_rps:.6f}",
            f"{gy_rps:.6f}",
            f"{gz_rps:.6f}",
        ])

    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "send_time_s", "time_s",
            "ax_mpss", "ay_mpss", "az_mpss",
            "gx_rps", "gy_rps", "gz_rps",
        ])
        w.writerows(rows)
    return path


def write_wheel_csv(out_dir: Path, trajectory_rows, sensor_name: str = "wheel_speeds"):
    """
    Writes wheel-speed CSV in MSA's documented format.
    """
    path = out_dir / f"{sensor_name}.csv"
    rows = []
    for (t, x, y, yaw, omega, v_l, v_r) in trajectory_rows:
        send_time = t + 0.0008
        rows.append([
            f"{send_time:.6f}",
            f"{t:.6f}",
            f"{v_l:.6f}",
            f"{v_r:.6f}",
        ])

    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["send_time_s", "time_s", "wheel_left_mps", "wheel_right_mps"])
        w.writerows(rows)
    return path


def write_lidar_placeholder(out_dir: Path, sensor_name: str = "lidar_front"):
    """
    MSA expects .pcap files with raw UDP packets. We write a stub file with
    a brief note for the reader — the real pipeline would dump packets via
    tcpdump or a manufacturer SDK.
    """
    path = out_dir / f"{sensor_name}.pcap.stub.txt"
    with open(path, "w") as f:
        f.write(
            "Placeholder for MSA lidar input.\n"
            "Real format: raw UDP packets in <sensor_name>.pcap captured\n"
            "with tcpdump (Velodyne, Ouster, Hesai, etc.).\n"
            "Accompanied by a metadata.json with manufacturer intrinsics\n"
            "(beam angles, etc.) per MSA's documentation.\n"
        )
    return path


def write_camera_placeholder(out_dir: Path, sensor_name: str = "front_stereo_camera"):
    cam_dir = out_dir / sensor_name
    cam_dir.mkdir(exist_ok=True)
    note = cam_dir / "README.txt"
    with open(note, "w") as f:
        f.write(
            "Placeholder for camera frames.\n"
            "MSA format: one .jpg per frame, filename = exposure timestamp.\n"
            "Example: 1700000000.123456.jpg\n"
        )
    return cam_dir


def write_all(out_dir: Path, trajectory_rows):
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    paths.append(write_imu_csv(out_dir, trajectory_rows))
    paths.append(write_wheel_csv(out_dir, trajectory_rows))
    paths.append(write_lidar_placeholder(out_dir))
    paths.append(write_camera_placeholder(out_dir))
    return paths
