"""Ultrasonic and relative yaw measurements."""
from pybricks.ev3devices import UltrasonicSensor
from pybricks.iodevices import Ev3devSensor
import config


class Sensors:
    def __init__(self):
        self.ultrasonic = UltrasonicSensor(config.US_PORT)
        self.gyro = Ev3devSensor(config.GYRO_PORT)
        self.yaw_offset = 0

    def calibrate(self, sleep):
        # The vehicle must remain stationary.
        self.gyro.read(config.GYRO_MODE)
        sleep(config.GYRO_SETTLE_MS)
        self.yaw_offset, _ = self.gyro.read(config.GYRO_MODE)

    def distance(self):
        return self.ultrasonic.distance()

    def yaw(self):
        raw_yaw, yaw_rate = self.gyro.read(config.GYRO_MODE)
        return yaw_rate, raw_yaw - self.yaw_offset
