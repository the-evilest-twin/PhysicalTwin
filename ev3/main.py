#!/usr/bin/env pybricks-micropython
"""Standalone forward trial with local obstacle braking and buffered CSV."""
from pybricks.tools import StopWatch, wait
import config
from motors import DriveMotors
from sensors import Sensors
from telemetry import make_record, write_csv


def run_trial(motors, sensor_factory=Sensors, watch_factory=StopWatch, sleep=wait):
    records = []
    drive_start = None
    stop_time = None
    stop_reason = ""

    try:
        # Prepare before sensor initialization; any later failure brakes motors.
        motors.prepare()
        sensors = sensor_factory()
        sensors.calibrate(sleep)
        watch = watch_factory()

        while True:
            t = watch.time()
            distance = sensors.distance()

            if stop_time is None:
                if distance <= 0 or distance > config.US_MAX_READING_MM:
                    stop_reason = "INVALID_DISTANCE"
                elif distance <= config.STOP_DISTANCE_MM:
                    stop_reason = "OBSTACLE"
                elif (drive_start is not None
                      and t - drive_start >= config.MAX_DRIVE_MS):
                    stop_reason = "TIME_LIMIT"
                elif drive_start is None:
                    drive_start = watch.time()
                    motors.start_forward()

                if stop_reason:
                    motors.brake()
                    stop_time = watch.time()

            # Keep original acquisition order: gyro, then motor encoders.
            yaw = sensors.yaw()
            records.append(make_record(t, len(records), distance,
                                       motors.read(), yaw, stop_reason))

            if (stop_time is not None
                    and watch.time() - stop_time >= config.POST_STOP_MS):
                break

            remaining = config.LOOP_PERIOD_MS - (watch.time() - t)
            if remaining > 0:
                sleep(remaining)
    finally:
        motors.shutdown()
        write_csv(records)


def main():
    run_trial(DriveMotors())


if __name__ == "__main__":
    main()
