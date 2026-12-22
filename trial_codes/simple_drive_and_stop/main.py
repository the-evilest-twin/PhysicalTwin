#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
left = Motor(Port.D)
right = Motor(Port.A)
steering = Motor(Port.C)
sensor = UltrasonicSensor(Port.S2)

ev3.speaker.beep()
steering.reset_angle(0)   # point the front wheels straight before starting

# test steering
steering.run_target(200, 30)
steering.run_target(200, -30)
steering.run_target(200, 0)

# drive until something is closer than 20 cm
left.run(300)
right.run(300)
while sensor.distance() > 200:   # distance is in mm
    wait(10)

left.brake()
right.brake()
ev3.speaker.beep()