"""Stable CSV schema shared by the standalone trial and PC logger."""

HEADERS = (
    "timestamp_ms", "sequence_id", "us_front_distance_mm",
    "motor_rl_speed_deg_s", "motor_rl_angle_deg",
    "motor_rr_speed_deg_s", "motor_rr_angle_deg",
    "motor_steer_speed_deg_s", "motor_steer_angle_deg",
    "gyro_yaw_rate_deg_s", "gyro_yaw_angle_deg",
    "stop_reason",
)


def make_record(timestamp, sequence_id, distance, motor_values, yaw_values,
                stop_reason):
    return ((timestamp, sequence_id, distance) + motor_values
            + yaw_values + (stop_reason,))


def write_csv(records):
    # Only emit telemetry after the motors have been stopped.
    print(",".join(HEADERS))
    for record in records:
        print(",".join(str(value) for value in record))
