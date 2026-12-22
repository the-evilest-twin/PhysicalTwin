"""Physical Twin hardware mapping and standalone trial settings."""
from pybricks.parameters import Port

# Verified on the current vehicle. Positive rear motor speeds drive forward.
REAR_LEFT_PORT = Port.D
REAR_RIGHT_PORT = Port.A
STEERING_PORT = Port.C
US_PORT = Port.S2
GYRO_PORT = Port.S3

DRIVE_SPEED_DEG_S = 150  # Motor shaft speed, not wheel/vehicle speed.
MAX_DRIVE_MS = 10000
STOP_DISTANCE_MM = 150
LOOP_PERIOD_MS = 50
POST_STOP_MS = 1000
GYRO_SETTLE_MS = 500
US_MAX_READING_MM = 2550  # Includes the observed no-echo reading.
GYRO_MODE = "GYRO-G&A"
