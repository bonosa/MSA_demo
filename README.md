# MSA Calibration Anywhere — Demo Workflow

A small, self-contained Python project that simulates the data-capture and
calibration-output workflow described in
[Main Street Autonomy's public documentation](https://docs.mainstreetautonomy.com).

**Author:** Saroj Bono
**Purpose:** A self-study project to internalize MSA's data formats, sensor
conventions, and calibration-output schema. Not affiliated with MSA.

## What this demo does

1. **Generates a synthetic sensor rig** — a small mobile robot with a 3D lidar,
   a stereo camera, a chassis IMU, and two wheel encoders. Each sensor has a
   known 6-DoF pose relative to `base_link`.
2. **Simulates a figure-8 capture maneuver** (MSA's recommended motion) over
   60 seconds, producing per-sensor data files in the formats MSA's
   documentation specifies:
   - `lidar_front.pcap` (placeholder — see notes)
   - `main_imu.csv` with the documented header
   - `wheel_speeds.csv` with the documented header
   - Camera images stored as `<sensor>/<timestamp>.jpg` (placeholder)
3. **Emits a calibration-output YAML** in MSA's documented format — extrinsics
   as `[x, y, z, qx, qy, qz, qw]` relative to `base_link`, plus
   `axle_track_m`, `left_speed_gain`, and `right_speed_gain`.
4. **Verifies the output** — parses the YAML back, reconstructs the transform
   tree, and prints a sanity check.

## Why I built this

I'm pursuing a role at MSA. Rather than just claiming familiarity with
calibration workflows, I wanted to demonstrate that I have read MSA's
documentation closely enough to:

- Produce data files in the exact formats MSA expects on ingest
- Emit a calibration-output YAML matching MSA's published schema
- Reason about sensor frames, quaternions, and time offsets in code

The simulator is intentionally simple. It is not a calibration *algorithm* —
that's MSA's IP. It's a calibration *workflow harness* that exercises the
same data contracts MSA's engineers and customers work with every day.

## Run it

```
pip install -r requirements.txt
python src/main.py
```

Outputs land in `output/`:
- `output/capture/` — simulated data files (CSV format)
- `output/calibration.yaml` — calibration result in MSA format
- `output/verify.txt` — round-trip sanity check

## Project layout

```
msa_demo/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py               # entry point
│   ├── rig.py                # sensor rig definition
│   ├── trajectory.py         # figure-8 motion generator
│   ├── capture.py            # writes CSV/data files
│   ├── calibration_output.py # writes MSA-format YAML
│   └── verify.py             # round-trip parse + sanity check
└── docs/
    └── notes.md              # what I learned from MSA's docs
```

## Notes / honesty

- **Lidar `.pcap` files and camera JPEGs are stubbed** — generating real packet
  captures or rendered imagery would add a lot of dependencies for little
  demonstrative value. The CSV outputs (IMU, wheels) are real and match
  MSA's documented schema exactly.
- **Quaternions** use `[qx, qy, qz, qw]` ordering per MSA's docs, NOT scipy's
  default `[qw, qx, qy, qz]`. Easy thing to get wrong; worth flagging.
- **Coordinate frames** follow ROS convention (x-forward, y-left, z-up).
  MSA's output uses `base_link` as the parent frame.

## What this proves I understand

- ROS bag / .mcap / .pcap / .csv as MSA's accepted input formats
- The figure-8 capture pattern and why it provides observability
- Sensor extrinsics as 6-DoF transforms (`xyz` + quaternion `xyzw`)
- Intrinsics vs. extrinsics vs. time offsets as separable calibration outputs
- Wheel-encoder calibration parameters (`axle_track_m`, speed gains)
- The split between "data the customer captures" and "calibration MSA generates"
