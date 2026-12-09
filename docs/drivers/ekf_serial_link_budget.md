# EKF on Lab Serial Link — Bandwidth Analysis

## Context

Robot navigation requires filtered odometry from the EKF (Extended Kalman Filter) fusing wheel odometry and gyroscope data. On real hardware, the robot uses CAN or Ethernet. In the lab (Gate A, Teensy-based), all sensor data flows over a single **serial link at 115,200 baud**.

## Serial Link Budget

**Available capacity:**
- Baud rate: 115,200 bps
- Effective payload: ~90% (accounting for UART framing)
- Usable bandwidth: **~103.7 kbit/s**

**Current load:**
- Wheel odometry (`/odom/unfiltered`): 1 Hz, ~96 bytes/msg → **~768 bit/s**
- Motor feedback, encoder readouts, and low-rate status: ~100 bit/s
- **Total without IMU:** ~1–2 kbit/s (well below budget)

## IMU Topic Comparison

### `/imu/data` (processed)
- Full IMU output: accelerometer (x, y, z), gyroscope (x, y, z), quaternion, covariance
- Size: ~240 bytes/msg
- Rate: 30 Hz (EKF update rate)
- **Throughput: 30 × 240 × 8 = 57.6 kbit/s**
- **Bandwidth with odometry: ~58.4 kbit/s** ✅ Within budget

### `/imu/data_raw` (raw gyro only)
- Raw gyroscope (x, y, z) only, no orientation or accel
- Size: ~48 bytes/msg
- Rate: 30 Hz
- **Throughput: 30 × 48 × 8 = 11.5 kbit/s**
- **Bandwidth with odometry: ~12.3 kbit/s** ✅ Well within budget, margin for future expansion

## Why Raw Gyro Works

The EKF configuration (`ekf.yaml`) uses **only gyroscope Z (yaw rate)** for state fusion:
- Accelerometer: disabled (IMU tilted ~14°, unreliable)
- Orientation (quaternion): disabled (no valid orientation estimate from hardware)
- Yaw rate (angular_velocity.z): **enabled** ✓

**Insight:** Sending full `/imu/data` with accelerometer + quaternion wastes 80% of bandwidth on unused channels. Using raw `/imu/data_raw` with only gyro data delivers the same fusion quality with 1/5th the serial overhead.

## Test Configuration

The EKF is configured to:
- Read `/imu/data_raw` (raw gyroscope) at 30 Hz
- Fuse with `/odom/unfiltered` (1 Hz) from wheel encoders
- Output filtered odometry on `/odom` for Nav2

**Serial budget with this config:**
- Odometry: 768 bit/s
- Raw gyro: 11,520 bit/s
- **Total: 12.3 kbit/s** (~12% of available bandwidth)

Leaves ample headroom (90%) for:
- Encoder feedback
- Motor commands
- Status messages (watchdog, fault codes, battery voltage)
- Future sensor additions

## Deployment Notes

- **Lab (Gate A, serial):** Use `/imu/data_raw` ← this config
- **Real robot (CAN/Ethernet):** Can use full `/imu/data` if needed (unlimited bandwidth)
- **Future:** If more IMU channels needed (e.g., roll/pitch estimates), upgrade to Ethernet gateway; don't attempt on serial

---

**Test:** PB-NAV-06 (EKF on firmware rates)  
**Evidence level:** L2 (SIL/sim validation)
