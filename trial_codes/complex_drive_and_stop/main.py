#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, UltrasonicSensor, GyroSensor
from pybricks.parameters import Port, Stop
from pybricks.tools import wait, StopWatch

ev3 = EV3Brick()
left = Motor(Port.D)
right = Motor(Port.A)
steering = Motor(Port.C)
sensor = UltrasonicSensor(Port.S2)
gyro = GyroSensor(Port.S3)          # adjust the port to where you plugged it in

# ---------------- Tuning ----------------
CRUISE_SPEED = 400      # deg/s, normal speed
SLOW_SPEED = 150        # deg/s, while avoiding
ACCEL_STEP = 15         # speed change per loop (smooth ramp up/down)

SLOW_DIST = 400         # mm: object this close AND approaching -> avoid
NEAR_DIST = 250         # mm: object this close -> avoid, even if not approaching
STOP_DIST = 120         # mm: too close -> stop
CLEAR_DIST = 500        # mm: way is clear above this
CLEAR_TIME = 600        # ms the way must stay clear before speeding up again
CLOSING_SPEED = 100     # mm/s: how fast distance must shrink to count as "approaching"

MAX_STEER = 30          # deg, same range as your steering test
KP_HEADING = 1.5        # steering degrees per degree of heading error
STEER_SIGN = 1          # flip to -1 if the car steers the wrong way to correct heading

MAX_AVOIDS = 3          # this many avoid events ...
AVOID_WINDOW = 6000     # ... within this many ms = "more objects near" -> stop
LOOP_MS = 20

CRUISE, AVOID, STOP = "CRUISE", "AVOID", "STOP"


def clamp(value, low, high):
    return max(low, min(high, value))


def drive(speed):
    left.run(speed)
    right.run(speed)


def steer_to(angle):
    steering.run_target(400, clamp(angle, -MAX_STEER, MAX_STEER),
                        then=Stop.HOLD, wait=False)


# ---------------- Startup ----------------
ev3.speaker.beep()
steering.reset_angle(0)
steer_to(0)
wait(300)

# Keep the car still while the gyro zeroes
wait(1000)
gyro.reset_angle(0)
target_heading = 0       # heading we try to hold while cruising

clock = StopWatch()
state = CRUISE
speed = 0
avoid_dir = 1            # +1 / -1: which way we steer away (alternates each time)
avoid_times = []         # timestamps of recent avoid events
clear_since = None       # when the way first looked clear
prev_dist = sensor.distance()
prev_time = clock.time()

while True:
    now = clock.time()
    dist = sensor.distance()

    # How fast is the distance shrinking? (mm/s, positive = approaching)
    dt = now - prev_time
    closing = 0
    if dt >= 100:
        closing = (prev_dist - dist) * 1000 / dt
        prev_dist = dist
        prev_time = now

    # Track how long the way has been clear
    if dist > CLEAR_DIST:
        if clear_since is None:
            clear_since = now
    else:
        clear_since = None
    is_clear = clear_since is not None and now - clear_since >= CLEAR_TIME

    # Forget old avoid events
    avoid_times = [t for t in avoid_times if now - t < AVOID_WINDOW]

    # ---------------- State machine ----------------
    if dist < STOP_DIST or len(avoid_times) >= MAX_AVOIDS:
        if state != STOP:
            ev3.speaker.beep(frequency=300, duration=200)
        state = STOP

    elif state == CRUISE:
        approaching = dist < SLOW_DIST and closing > CLOSING_SPEED
        if approaching or dist < NEAR_DIST:
            state = AVOID
            avoid_times.append(now)
            avoid_dir = -avoid_dir          # alternate sides on repeated avoids
            ev3.speaker.beep(frequency=800, duration=80)

    elif state == AVOID:
        if is_clear:
            # Keep the new heading as the new "straight" and speed up again
            target_heading = gyro.angle()
            state = CRUISE

    elif state == STOP:
        if is_clear:
            avoid_times = []
            target_heading = gyro.angle()
            clear_since = None
            state = CRUISE
            ev3.speaker.beep(frequency=1000, duration=80)

    # ---------------- Actions per state ----------------
    if state == CRUISE:
        target_speed = CRUISE_SPEED
        error = gyro.angle() - target_heading
        steer_to(-STEER_SIGN * KP_HEADING * error)

    elif state == AVOID:
        target_speed = SLOW_SPEED
        steer_to(avoid_dir * MAX_STEER)

    else:  # STOP
        target_speed = 0
        steer_to(0)

    # Smooth speed ramp toward the target
    if speed < target_speed:
        speed = min(speed + ACCEL_STEP, target_speed)
    elif speed > target_speed:
        speed = max(speed - ACCEL_STEP * 2, target_speed)   # brake a bit faster

    if speed == 0:
        left.brake()
        right.brake()
    else:
        drive(speed)

    wait(LOOP_MS)