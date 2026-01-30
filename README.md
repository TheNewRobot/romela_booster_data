# booster_ros2

ROS2 packages for Booster T1 robot data recording and sim2real analysis.

## Packages

| Package | Description |
|---------|-------------|
| `booster_msgs` | Custom message definitions for Booster T1 |
| `booster_recorder` | Rosbag extraction tools for sim2real |

## Installation

```bash
# Clone into your ROS2 workspace
cd ~/ros2_ws/src
git clone <repo-url> booster_ros2

# Build
cd ~/ros2_ws
colcon build --packages-select booster_msgs booster_recorder
source install/setup.bash
```

## Usage

### 1. Recording Data (On Robot)

```bash
# Terminal 1: Start the hardware bridge
ros2 launch booster_hardware_bridge booster_bridge.launch.py

# Terminal 2: Record topics
ros2 bag record /booster/sensor_data /booster/motor_cmd /booster/control_cmd -o experiment_001
```

### 2. Extracting Data (Offline)

```bash
# Transfer rosbag from robot, then:
ros2 run booster_recorder extract_rosbag --bag ./experiment_001 --output ./data/
```

### Output CSVs

| File | Contents |
|------|----------|
| `commands.csv` | Velocity commands (vx, vy, vyaw) |
| `joint_states_actual.csv` | Measured joint positions/velocities/torques |
| `joint_states_commanded.csv` | Commanded joint positions/velocities/torques/gains |
| `imu.csv` | IMU data (rpy, gyro, acc) |

## Topics

| Topic | Message Type | Rate |
|-------|--------------|------|
| `/booster/sensor_data` | `BoosterSensorData` | 500 Hz |
| `/booster/motor_cmd` | `BoosterMotorCmd` | 500 Hz |
| `/booster/control_cmd` | `BoosterControlCmd` | 50 Hz |

## Joint Indexing

- **0-10**: Upper body (head, arms)
- **11-22**: Legs (locomotion policy)
  - 11-16: Left leg
  - 17-22: Right leg

## Requirements

- ROS2 Humble
- Ubuntu 22.04
- Booster SDK (robot only, not needed for offline extraction)