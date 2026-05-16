"""
MSA Calibration Anywhere — Demo Workflow
Entry point.

Runs the full demo pipeline:
  1. Define the sensor rig
  2. Generate a figure-8 trajectory
  3. Write captured data files in MSA's input formats
  4. Emit a calibration-output YAML in MSA's format
  5. Verify by parsing it back

Run:  python src/main.py
"""

from pathlib import Path

from rig import default_rig
from trajectory import generate, TrajectoryParams
from capture import write_all
from calibration_output import write_calibration
from verify import verify


def main():
    project_root = Path(__file__).resolve().parents[1]
    out = project_root / "output"
    capture_dir = out / "capture"
    cal_yaml = out / "calibration.yaml"
    report = out / "verify.txt"

    print("MSA Calibration Anywhere — demo workflow")
    print("-" * 50)

    sensors = default_rig()
    print(f"Defined sensor rig with {len(sensors)} sensors:")
    for s in sensors:
        print(f"  - {s.name} ({s.sensor_type})")

    print("\nGenerating 60s figure-8 trajectory at 100Hz...")
    traj = generate(TrajectoryParams())
    print(f"  {len(traj)} samples generated")

    print(f"\nWriting capture data to {capture_dir} ...")
    paths = write_all(capture_dir, traj)
    for p in paths:
        print(f"  wrote {p.relative_to(project_root)}")

    print(f"\nWriting calibration YAML to {cal_yaml.relative_to(project_root)} ...")
    write_calibration(cal_yaml, sensors)

    print(f"\nVerifying YAML ...")
    text = verify(cal_yaml, report)
    print(text)

    print(f"Done. See {out.relative_to(project_root)}/")


if __name__ == "__main__":
    main()
