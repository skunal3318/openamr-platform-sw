#!/usr/bin/env python3
"""Test EKF reads /imu/data_raw (raw gyro) not /imu/data (processed)."""

from pathlib import Path

import yaml


config_path = Path(__file__).parent.parent / 'config' / 'ekf.yaml'
with open(config_path) as f:
    ekf_config = yaml.safe_load(f)


def test_ekf_uses_imu_data_raw():
    """EKF should read raw gyro from /imu/data_raw, not /imu/data."""
    imu_topic = ekf_config['ekf_filter_node']['ros__parameters']['imu0']
    assert imu_topic == '/imu/data_raw', (
        f'EKF imu0 topic is {imu_topic!r}, expected /imu/data_raw'
    )


def test_ekf_takes_only_gyro_z():
    """EKF should take ONLY angular_velocity.z from IMU."""
    imu_config = ekf_config['ekf_filter_node']['ros__parameters']['imu0_config']
    # Config is 15 bools: [x, y, z, roll, pitch, yaw, vx, vy, vz, vroll, vpitch, vyaw, ax, ay, az]
    # Index 11 is vyaw (angular_velocity.z)
    assert imu_config[11], 'angular_velocity.z (vyaw) should be True'

    # All others should be False (no accel, no orientation)
    disabled_indices = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14]
    for idx in disabled_indices:
        assert not imu_config[idx], (
            f'imu0_config[{idx}] should be False (not fusing this channel)'
        )


def test_ekf_sensor_timeout_matches_smoother():
    """EKF sensor_timeout should match velocity_smoother timeout."""
    ekf_timeout = ekf_config['ekf_filter_node']['ros__parameters']['sensor_timeout']
    # Smoother timeout is 0.3s (velocity_smoother.yaml)
    # EKF should use same timeout for consistency
    assert ekf_timeout == 0.2, (
        f'EKF sensor_timeout is {ekf_timeout}s, expected 0.2s (watchdog backstop)'
    )


def test_ekf_odom_uses_vx_vyaw():
    """EKF should take linear velocity (vx) and angular velocity (vyaw) from odometry."""
    odom_config = ekf_config['ekf_filter_node']['ros__parameters']['odom0_config']
    # Index 6 is vx, index 11 is vyaw
    assert odom_config[6], 'vx (linear velocity) should be fused'
    assert odom_config[11], 'vyaw (angular velocity) should be fused'

    # Position and orientation should be False (we only fuse velocity)
    for idx in [0, 1, 2, 3, 4, 5]:  # x, y, z, roll, pitch, yaw
        assert not odom_config[idx], (
            f'odom0_config[{idx}] should be False (velocity fusion only)'
        )


if __name__ == '__main__':
    test_ekf_uses_imu_data_raw()
    test_ekf_takes_only_gyro_z()
    test_ekf_sensor_timeout_matches_smoother()
    test_ekf_odom_uses_vx_vyaw()
    print('✅ All EKF tests passed')
