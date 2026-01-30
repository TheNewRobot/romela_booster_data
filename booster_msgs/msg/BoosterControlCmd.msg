# Booster control command message
# Contains high-level velocity commands

# Velocity commands
float32 vx                      # Forward velocity (m/s)
float32 vy                      # Lateral velocity (m/s)
float32 vyaw                    # Yaw velocity (rad/s)

# Mode switching flags
bool start_custom_mode          # Switch to custom mode
bool start_rl_gait              # Start RL gait

# Timestamp
builtin_interfaces/Time timestamp
