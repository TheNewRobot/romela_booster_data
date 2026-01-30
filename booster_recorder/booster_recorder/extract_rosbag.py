#!/usr/bin/env python3
"""
Extract Booster T1 rosbag data to CSV files for sim2real analysis.

Usage:
    ros2 run booster_recorder extract_rosbag --bag <path> --output <dir>
"""

import argparse
import os
import csv
from pathlib import Path

from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
import rosbag2_py


# Topic configuration
TOPICS = {
    'sensor_data': '/booster/sensor_data',
    'motor_cmd': '/booster/motor_cmd',
    'control_cmd': '/booster/control_cmd',
}

NUM_JOINTS = 23


def get_rosbag_options(bag_path: str):
    """Create rosbag reader options."""
    storage_options = rosbag2_py.StorageOptions(uri=bag_path, storage_id='sqlite3')
    converter_options = rosbag2_py.ConverterOptions(
        input_serialization_format='cdr',
        output_serialization_format='cdr'
    )
    return storage_options, converter_options


def extract_rosbag(bag_path: str, output_dir: str):
    """Extract rosbag data to CSV files."""
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Open rosbag
    storage_options, converter_options = get_rosbag_options(bag_path)
    reader = rosbag2_py.SequentialReader()
    reader.open(storage_options, converter_options)
    
    # Get topic types
    topic_types = {}
    for topic_info in reader.get_all_topics_and_types():
        topic_types[topic_info.name] = topic_info.type
    
    # Check which topics are available
    available_topics = set(topic_types.keys())
    print(f"Available topics in bag: {available_topics}")
    
    for name, topic in TOPICS.items():
        if topic in available_topics:
            print(f"  ✓ Found {name}: {topic}")
        else:
            print(f"  ✗ Missing {name}: {topic}")
    
    # Initialize data storage
    sensor_data_msgs = []
    motor_cmd_msgs = []
    control_cmd_msgs = []
    
    # Track first timestamp for relative timing
    first_timestamp = None
    
    # Read all messages
    print("\nReading messages...")
    msg_count = 0
    
    while reader.has_next():
        topic, data, timestamp = reader.read_next()
        
        if first_timestamp is None:
            first_timestamp = timestamp
        
        rel_time = (timestamp - first_timestamp) / 1e9  # Convert to seconds
        
        if topic == TOPICS['sensor_data']:
            msg_type = get_message(topic_types[topic])
            msg = deserialize_message(data, msg_type)
            sensor_data_msgs.append((rel_time, msg))
            
        elif topic == TOPICS['motor_cmd']:
            msg_type = get_message(topic_types[topic])
            msg = deserialize_message(data, msg_type)
            motor_cmd_msgs.append((rel_time, msg))
            
        elif topic == TOPICS['control_cmd']:
            msg_type = get_message(topic_types[topic])
            msg = deserialize_message(data, msg_type)
            control_cmd_msgs.append((rel_time, msg))
        
        msg_count += 1
        if msg_count % 1000 == 0:
            print(f"  Processed {msg_count} messages...")
    
    print(f"  Total: {msg_count} messages")
    print(f"  sensor_data: {len(sensor_data_msgs)}")
    print(f"  motor_cmd: {len(motor_cmd_msgs)}")
    print(f"  control_cmd: {len(control_cmd_msgs)}")
    
    # Write CSVs
    print("\nWriting CSV files...")
    
    if control_cmd_msgs:
        write_commands_csv(control_cmd_msgs, output_dir)
    
    if sensor_data_msgs:
        write_joint_states_actual_csv(sensor_data_msgs, output_dir)
        write_imu_csv(sensor_data_msgs, output_dir)
    
    if motor_cmd_msgs:
        write_joint_states_commanded_csv(motor_cmd_msgs, output_dir)
    
    print(f"\nDone! Output written to: {output_dir}")


def write_commands_csv(msgs: list, output_dir: str):
    """Write velocity commands to CSV."""
    filepath = os.path.join(output_dir, 'commands.csv')
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'vx', 'vy', 'vyaw'])
        
        for rel_time, msg in msgs:
            writer.writerow([
                f'{rel_time:.6f}',
                f'{msg.vx:.6f}',
                f'{msg.vy:.6f}',
                f'{msg.vyaw:.6f}'
            ])
    
    print(f"  ✓ commands.csv ({len(msgs)} rows)")


def write_joint_states_actual_csv(msgs: list, output_dir: str):
    """Write actual joint states from sensor data to CSV."""
    filepath = os.path.join(output_dir, 'joint_states_actual.csv')
    
    # Build header
    header = ['timestamp']
    header += [f'q_{i}' for i in range(NUM_JOINTS)]
    header += [f'dq_{i}' for i in range(NUM_JOINTS)]
    header += [f'tau_{i}' for i in range(NUM_JOINTS)]
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        
        for rel_time, msg in msgs:
            row = [f'{rel_time:.6f}']
            row += [f'{q:.6f}' for q in msg.joint_positions]
            row += [f'{dq:.6f}' for dq in msg.joint_velocities]
            row += [f'{tau:.6f}' for tau in msg.joint_torques]
            writer.writerow(row)
    
    print(f"  ✓ joint_states_actual.csv ({len(msgs)} rows)")


def write_joint_states_commanded_csv(msgs: list, output_dir: str):
    """Write commanded joint states from motor commands to CSV."""
    filepath = os.path.join(output_dir, 'joint_states_commanded.csv')
    
    # Build header
    header = ['timestamp']
    header += [f'q_{i}' for i in range(NUM_JOINTS)]
    header += [f'dq_{i}' for i in range(NUM_JOINTS)]
    header += [f'tau_{i}' for i in range(NUM_JOINTS)]
    header += [f'kp_{i}' for i in range(NUM_JOINTS)]
    header += [f'kd_{i}' for i in range(NUM_JOINTS)]
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        
        for rel_time, msg in msgs:
            row = [f'{rel_time:.6f}']
            row += [f'{q:.6f}' for q in msg.joint_positions]
            row += [f'{dq:.6f}' for dq in msg.joint_velocities]
            row += [f'{tau:.6f}' for tau in msg.joint_torques]
            row += [f'{kp:.6f}' for kp in msg.joint_kp]
            row += [f'{kd:.6f}' for kd in msg.joint_kd]
            writer.writerow(row)
    
    print(f"  ✓ joint_states_commanded.csv ({len(msgs)} rows)")


def write_imu_csv(msgs: list, output_dir: str):
    """Write IMU data to CSV."""
    filepath = os.path.join(output_dir, 'imu.csv')
    
    header = [
        'timestamp',
        'roll', 'pitch', 'yaw',
        'gyro_x', 'gyro_y', 'gyro_z',
        'acc_x', 'acc_y', 'acc_z'
    ]
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        
        for rel_time, msg in msgs:
            writer.writerow([
                f'{rel_time:.6f}',
                f'{msg.imu_rpy[0]:.6f}',
                f'{msg.imu_rpy[1]:.6f}',
                f'{msg.imu_rpy[2]:.6f}',
                f'{msg.imu_gyro[0]:.6f}',
                f'{msg.imu_gyro[1]:.6f}',
                f'{msg.imu_gyro[2]:.6f}',
                f'{msg.imu_acc[0]:.6f}',
                f'{msg.imu_acc[1]:.6f}',
                f'{msg.imu_acc[2]:.6f}'
            ])
    
    print(f"  ✓ imu.csv ({len(msgs)} rows)")


def main():
    parser = argparse.ArgumentParser(
        description='Extract Booster T1 rosbag data to CSV files'
    )
    parser.add_argument(
        '--bag', '-b',
        type=str,
        required=True,
        help='Path to rosbag directory'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        required=True,
        help='Output directory for CSV files'
    )
    
    args = parser.parse_args()
    
    # Validate bag path
    if not os.path.exists(args.bag):
        print(f"Error: Bag path does not exist: {args.bag}")
        return 1
    
    extract_rosbag(args.bag, args.output)
    return 0


if __name__ == '__main__':
    exit(main())