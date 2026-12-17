#!/usr/bin/env pybricks-micropython

from pybricks.hubs import EV3Brick

ev3 = EV3Brick()
ev3.speaker.beep()

print("EV3 connection successful")