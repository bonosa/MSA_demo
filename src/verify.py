"""
Round-trip verification: parse the calibration YAML we just wrote,
reconstruct the transforms, and report a sanity check.
"""

from pathlib import Path
import numpy as np
import yaml


def quat_to_matrix(qxyzw):
    """Convert [qx, qy, qz, qw] to a 3x3 rotation matrix (right-handed, active)."""
    qx, qy, qz, qw = qxyzw
    n = qx * qx + qy * qy + qz * qz + qw * qw
    if n < 1e-12:
        return np.eye(3)
    s = 2.0 / n
    return np.array([
        [1 - s * (qy * qy + qz * qz), s * (qx * qy - qz * qw), s * (qx * qz + qy * qw)],
        [s * (qx * qy + qz * qw), 1 - s * (qx * qx + qz * qz), s * (qy * qz - qx * qw)],
        [s * (qx * qz - qy * qw), s * (qy * qz + qx * qw), 1 - s * (qx * qx + qy * qy)],
    ])


def verify(yaml_path: Path, report_path: Path) -> str:
    with open(yaml_path) as f:
        data = yaml.safe_load(f)

    lines = []
    lines.append(f"Verifying {yaml_path.name}")
    lines.append("=" * 60)

    extr = data.get("extrinsics", {})
    lines.append(f"Sensors found: {len(extr)}")

    for name, t in extr.items():
        val = t["value"]
        xyz = val[:3]
        q = val[3:]
        R = quat_to_matrix(q)
        det = np.linalg.det(R)
        q_norm = float(np.linalg.norm(q))
        ok_q = abs(q_norm - 1.0) < 1e-6
        ok_det = abs(det - 1.0) < 1e-6
        lines.append(
            f"  {name:24s}  parent={t['parent']:10s}  "
            f"xyz=({xyz[0]:+.3f},{xyz[1]:+.3f},{xyz[2]:+.3f}) m  "
            f"|q|={q_norm:.6f} ({'ok' if ok_q else 'FAIL'})  "
            f"det(R)={det:.6f} ({'ok' if ok_det else 'FAIL'})"
        )

    wc = data.get("wheel_calibration", {})
    lines.append("")
    lines.append("Wheel calibration:")
    for k, v in wc.items():
        lines.append(f"  {k}: {v}")

    text = "\n".join(lines) + "\n"
    with open(report_path, "w") as f:
        f.write(text)
    return text
