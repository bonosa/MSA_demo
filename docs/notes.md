# Notes from reading MSA's public documentation

These are my study notes while building this demo. Not meant to be exhaustive
— just the things I needed to internalize to write code that produces files
MSA's pipeline would accept.

## Input data formats (from "Capturing data")

| Sensor | Container | Notes |
|---|---|---|
| Lidar | `<name>.pcap` (raw UDP) + `metadata.json` | Manufacturer intrinsics in metadata |
| Camera | `<name>/<exposure_ts>.jpg` | Filename IS the timestamp |
| IMU | `<name>.csv` | Specific column order, see below |
| Wheel encoders / speeds | `<name>.csv` | Specific column order, see below |
| Optional | ROS bag (`.bag`, `.mcap`, `.db3`) | Standard ROS message types |

### IMU CSV columns
`send_time_s, time_s, ax_mpss, ay_mpss, az_mpss, gx_rps, gy_rps, gz_rps`

- `send_time_s` = recording timestamp
- `time_s` = actual measurement timestamp (preferred from hardware)
- accel in m/s², gyro in rad/s

### Wheel CSV columns
`send_time_s, time_s, wheel_left_mps, wheel_right_mps`

## Capture procedure

- Two figure-8 movements, circles >1m diameter, non-overlapping
- 60s typical, ≤5 min max
- Move close (≤1m) to tall textured static structure
- Continuous recording, no drops, no duplicate topics from multiple
  `rosbag record` instances
- Hardware timestamps preferred but not required

## Output format (from "Calibration output")

### Extrinsics YAML
```yaml
<sensor_name>:
  parent: "base_link"
  child: "<sensor_name>"
  value: [x_m, y_m, z_m, qx, qy, qz, qw]
```

**Quaternion order is `[x, y, z, w]`** — easy to get wrong, since many
libraries (scipy.spatial.transform) default to `[w, x, y, z]`.

### Wheel calibration
```yaml
axle_track_m: <float>
left_speed_gain: <float>
right_speed_gain: <float>
```

### Other outputs from a full calibration
- Per-sensor intrinsics (lens distortion, focal length for cameras, etc.)
- Time offsets between sensors
- A URDF compatible with NVIDIA Isaac Perceptor
- Ground-relative-to-sensor transforms

## Things that made me go "huh, interesting"

1. **No checkerboards.** Calibration is recovered purely from sensor data
   during motion. The figure-8 provides the observability needed to separate
   intrinsics, extrinsics, and time offsets.

2. **Time offsets as a first-class calibration product.** A lot of pipelines
   assume hardware time-sync; MSA treats per-sensor time offsets as something
   to estimate.

3. **They'll work with imperfect timestamping.** The docs explicitly say to
   send the data anyway if you don't meet recommendations. Practical.

4. **The customer never sees the algorithm.** They upload, they download a
   YAML. The deployment model is calibration-as-a-service (plus an offline
   Docker option). That implies a very stable input/output contract — which
   is probably why the docs are so explicit about file formats.

## How this maps to my background

- **MATLAB-to-C++ porting at NAVSEA**: same engineering shape as taking a
  prototype algorithm and making it run in a production pipeline.
- **AUV/sonar real-time work**: same coordinate-frame and timing
  considerations as a multi-sensor calibration pipeline.
- **Automatic change detection**: same family of problem (matching sensor
  observations across time/poses) as lidar/camera re-observation in a
  figure-8 capture.
- **Qt GUI tooling**: relevant to whatever engineer-facing tools MSA builds
  on top of the calibration core.
