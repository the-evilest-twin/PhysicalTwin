#!/usr/bin/env pybricks-micropython

from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.iodevices import Ev3devSensor
from pybricks.parameters import Port, Stop
from pybricks.tools import StopWatch, wait

# Configuration
DRIVE_SPEED_DEG_S = 150  # 25 RPM at the motor shaft
MAX_DRIVE_MS = 10000
STOP_DISTANCE_MM = 150
LOOP_PERIOD_MS = 50
POST_STOP_MS = 1000

# Verified hardware mapping and positive forward direction
motor_rl = Motor(Port.D)
motor_rr = Motor(Port.A)
motor_steer = Motor(Port.C)
us_front = UltrasonicSensor(Port.S2)
gyro = Ev3devSensor(Port.S3)

headers = (
    "timestamp_ms", "sequence_id", "us_front_distance_mm",
    "motor_rl_speed_deg_s", "motor_rl_angle_deg",
    "motor_rr_speed_deg_s", "motor_rr_angle_deg",
    "motor_steer_speed_deg_s", "motor_steer_angle_deg",
    "gyro_yaw_rate_deg_s", "gyro_yaw_angle_deg",
    "stop_reason"
)

records = []

def brake():
    try:
        motor_rl.brake()
    finally:
        motor_rr.brake()

try:
    brake()
    # Centre steering manually before launching the program.
    motor_steer.hold()

    # Keep the robot stationary during gyro initialization.
    gyro.read("GYRO-G&A")
    wait(500)
    gyro_offset_deg, _ = gyro.read("GYRO-G&A")

    watch = StopWatch()
    drive_start = None
    stop_time = None
    stop_reason = ""

    while True:
        t = watch.time()
        distance = us_front.distance()

        # Check the distance before starting or continuing motion.
        if stop_time is None:
            if distance <= 0 or distance > 2550:
                stop_reason = "INVALID_DISTANCE"
            elif distance <= STOP_DISTANCE_MM:
                stop_reason = "OBSTACLE"
            elif drive_start is not None and t - drive_start >= MAX_DRIVE_MS:
                stop_reason = "TIME_LIMIT"
            elif drive_start is None:
                drive_start = watch.time()
                motor_rl.run_time(DRIVE_SPEED_DEG_S, MAX_DRIVE_MS,
                                  then=Stop.BRAKE, wait=False)
                motor_rr.run_time(DRIVE_SPEED_DEG_S, MAX_DRIVE_MS,
                                  then=Stop.BRAKE, wait=False)

            if stop_reason:
                brake()
                stop_time = watch.time()

        # Log all eleven original telemetry fields plus stop reason.
        raw_yaw, yaw_rate = gyro.read("GYRO-G&A")
        records.append((
            t, len(records), distance,
            motor_rl.speed(), motor_rl.angle(),
            motor_rr.speed(), motor_rr.angle(),
            motor_steer.speed(), motor_steer.angle(),
            yaw_rate, raw_yaw - gyro_offset_deg, stop_reason
        ))

        # Keep recording briefly after braking.
        if stop_time is not None and watch.time() - stop_time >= POST_STOP_MS:
            break

        remaining = LOOP_PERIOD_MS - (watch.time() - t)
        if remaining > 0:
            wait(remaining)

finally:
    # Brake before sending any buffered telemetry to the PC.
    try:
        brake()
    finally:
        motor_steer.stop()

    print(",".join(headers))
    for record in records:
        print(",".join(str(value) for value in record))
