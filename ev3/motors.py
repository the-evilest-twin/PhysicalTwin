"""Motor operations for the verified three-motor EV3 vehicle."""
from pybricks.ev3devices import Motor
from pybricks.parameters import Stop
import config


class DriveMotors:
    def __init__(self):
        self.rear_left = Motor(config.REAR_LEFT_PORT)
        self.rear_right = Motor(config.REAR_RIGHT_PORT)
        self.steering = Motor(config.STEERING_PORT)

    def prepare(self):
        self.brake()
        # The operator must centre steering manually before launching.
        self.steering.hold()

    def start_forward(self):
        self.rear_left.run_time(config.DRIVE_SPEED_DEG_S,
                                config.MAX_DRIVE_MS,
                                then=Stop.BRAKE, wait=False)
        self.rear_right.run_time(config.DRIVE_SPEED_DEG_S,
                                 config.MAX_DRIVE_MS,
                                 then=Stop.BRAKE, wait=False)

    def brake(self):
        try:
            self.rear_left.brake()
        finally:
            self.rear_right.brake()

    def shutdown(self):
        try:
            self.brake()
        finally:
            self.steering.stop()

    def read(self):
        return (
            self.rear_left.speed(), self.rear_left.angle(),
            self.rear_right.speed(), self.rear_right.angle(),
            self.steering.speed(), self.steering.angle(),
        )
