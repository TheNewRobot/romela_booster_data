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

### 1. Recording Data (On Robot in booster_perception computer)

**Terminal 1 — Start the hardware bridge:**
```bash
cd ~/Workspace/booster_sim2real/booster_bridge/ros2_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch booster_hardware_bridge robot_bridge.launch.py use_monitor:=false
```

**Terminal 2 — Record data:**
```bash
cd ~/Workspace/booster_sim2real/booster_bridge/ros2_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 bag record /booster/sensor_data /booster/motor_cmd /booster/control_cmd -o rosbags/$(date +%Y-%m-%d_%H-%M-%S)
```

If you run it with deploy_ros.py, then
```bash
source /opt/ros/humble/setup.bash
source ~/Workspace/booster_sim2real/booster_bridge/ros2_ws/install/setup.bash
cd ~/Workspace/booster_sim2real/booster_bridge/ros2_ws
ros2 bag record /booster/sensor_data /booster/control_cmd /booster/motor_cmd /booster/policy_obs /booster/policy_actions -o rosbags/$(date +%Y-%m-%d_%H-%M-%S)
```

**Useful checks:**
```bash
# Verify data is flowing (~500 Hz)
ros2 topic hz /booster/sensor_data

# View live data
ros2 topic echo /booster/sensor_data --once

# Inspect recording after capture
ros2 bag info 
```

**Note:** Run `colcon build` with conda deactivated if the workspace hasn't been built yet.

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


## Complete Joint Index Map (23 Joints)

| Index | Group | Joint Name | Default Position (rad) | Kp | Kd | Torque Limit (Nm) |
|-------|-------|------------|------------------------|----|----|-------------------|
| **0** | Head | Head Yaw | 0.0 | 20 | 0.2 | 7 |
| **1** | Head | Head Pitch | 0.0 | 20 | 0.2 | 7 |
| **2** | Left Arm | Shoulder Pitch | 0.2 | 20 | 0.5 | 10 |
| **3** | Left Arm | Shoulder Roll | -1.35 | 20 | 0.5 | 10 |
| **4** | Left Arm | Elbow Pitch | 0.0 | 20 | 0.5 | 10 |
| **5** | Left Arm | Elbow Yaw | -0.5 | 20 | 0.5 | 10 |
| **6** | Right Arm | Shoulder Pitch | 0.2 | 20 | 0.5 | 10 |
| **7** | Right Arm | Shoulder Roll | 1.35 | 20 | 0.5 | 10 |
| **8** | Right Arm | Elbow Pitch | 0.0 | 20 | 0.5 | 10 |
| **9** | Right Arm | Elbow Yaw | 0.5 | 20 | 0.5 | 10 |
| **10** | Waist | Waist Yaw | 0.0 | 200 | 5.0 | 30 |
| **11** | Left Leg | Hip Pitch | -0.2 | 200 | 5.0 | 60 |
| **12** | Left Leg | Hip Roll | 0.0 | 200 | 5.0 | 25 |
| **13** | Left Leg | Hip Yaw | 0.0 | 200 | 5.0 | 30 |
| **14** | Left Leg | Knee Pitch | 0.4 | 200 | 5.0 | 60 |
| **15** | Left Leg | Ankle Pitch* | -0.25 | 50 | 3.0 | 24 |
| **16** | Left Leg | Ankle Roll* | 0.0 | 50 | 3.0 | 15 |
| **17** | Right Leg | Hip Pitch | -0.2 | 200 | 5.0 | 60 |
| **18** | Right Leg | Hip Roll | 0.0 | 200 | 5.0 | 25 |
| **19** | Right Leg | Hip Yaw | 0.0 | 200 | 5.0 | 30 |
| **20** | Right Leg | Knee Pitch | 0.4 | 200 | 5.0 | 60 |
| **21** | Right Leg | Ankle Pitch* | -0.25 | 50 | 3.0 | 24 |
| **22** | Right Leg | Ankle Roll* | 0.0 | 50 | 3.0 | 15 |

*\* Parallel mechanism joints (indices 15, 16, 21, 22) — use torque control mode*


## Requirements

- ROS2 Humble
- Ubuntu 22.04
- Booster SDK (robot only, not needed for offline extraction)
