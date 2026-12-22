from pybricks.parameters import Port

# Sensor ports
US_PORT = Port.S2
GYRO_PORT = Port.S3

# Motor ports
MOTOR_PORTS = {
    "motor_a": Port.A,
    "motor_b": Port.B,
    "motor_c": Port.C,
    "motor_d": Port.D
}

# Select the actual rear-left motor port
REAR_LEFT_MOTOR = "motor_a"  # Change if necessary

# Measurement interval
SAMPLE_INTERVAL_MS = 100