#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.parameters import Port, Stop
from pybricks.tools import wait, StopWatch
from pybricks.messaging import BluetoothMailboxServer, TextMailbox

# Pair the EV3 and the PC once in the Bluetooth settings, but do NOT leave
# them connected. Start this script first, then run the gateway script on the PC.

# Define the EV3 brick, sensors, and the motors
ev3 = EV3Brick()
left = Motor(Port.D)        # rear left
right = Motor(Port.A)       # rear right
steering = Motor(Port.C)
us_sensor = UltrasonicSensor(Port.S2)

# ========= TUNING =========
CRUISE_SPEED = 200      # deg/s, normal speed
SLOW_SPEED = 50         # deg/s, while avoiding
ACCEL_STEP = 15         # speed increase per loop (smooth ramp up)

SLOW_DIST = 100         # mm: closer than this -> slow speed
STOP_DIST = 50          # mm: closer than this -> stop

MAX_STEER = 30          # deg
WHEEL_RATIO = 1.0       # wheel degrees per motor degree (change if geared)

# Steering command (from the PC) -> steering motor target angle
STEER_ANGLES = {
    "STRAIGHT": 0,
    "LEFT": -MAX_STEER,
    "RIGHT": MAX_STEER,
}

LOOP_MS = 200


def clamp(value, low, high):
    return max(low, min(high, value))


def drive(speed):
    left.run(speed)
    right.run(speed)


def stop_car():
    left.brake()
    right.brake()


def steer_to(angle):
    steering.run_target(400, clamp(angle, -MAX_STEER, MAX_STEER),
                        then=Stop.HOLD, wait=False)


def ramp_up(current, target):
    # Speed up gradually, but slow down immediately (obstacle ahead).
    if target > current:
        return min(current + ACCEL_STEP, target)
    return target


# ---------- message helpers: "key=value,key=value,..." ----------
def encode(fields):
    return ",".join(["%s=%s" % (k, v) for k, v in fields.items()])


def decode(text):
    out = {}
    for part in text.split(","):
        if "=" in part:
            key, value = part.split("=", 1)
            out[key] = value
    return out


# ---------- diagram steps ----------
def read_signals():
    # "Read sensor data" + "Map sensor data to signals"
    s = {}
    s["us_front_distance_mm"] = us_sensor.distance()
    s["motor_rl_speed_deg_s"] = left.speed()
    s["motor_rl_angle_deg"] = left.angle()
    s["motor_rr_speed_deg_s"] = right.speed()
    s["motor_rr_angle_deg"] = right.angle()
    s["motor_steer_speed_deg_s"] = steering.speed()
    s["motor_steer_angle_deg"] = steering.angle()
    return s


def translate_signals(s):
    # "Translate signals": motor values -> wheel values
    s["wheel_left_deg_s"] = int(s["motor_rl_speed_deg_s"] * WHEEL_RATIO)
    s["wheel_right_deg_s"] = int(s["motor_rr_speed_deg_s"] * WHEEL_RATIO)
    return s


def wait_for_command(seq):
    # "Wait for steering command over bluetooth": only accept the reply
    # that belongs to the message we just sent (same seq number).
    timer = StopWatch()
    while timer.time() < 1500:
        msg = cmd_mbox.read()
        if msg:
            fields = decode(msg)
            if fields.get("seq") == str(seq):
                return fields.get("cmd")
        wait(5)
    return None


# ========= SETUP =========
ev3.speaker.beep()
steering.reset_angle(0)
left.reset_angle(0)
right.reset_angle(0)
steer_to(0)
wait(300)

server = BluetoothMailboxServer()
sensor_mbox = TextMailbox("sensors", server)    # EV3 -> PC
cmd_mbox = TextMailbox("steering", server)      # PC -> EV3

ev3.screen.print("waiting for PC...")
server.wait_for_connection()
ev3.screen.print("connected")
ev3.speaker.beep()
wait(2000) # give the gateway time


# ========== START LOOP ==========
seq = 0
speed = 0
timer = StopWatch()

try:
    while True:
        loop_start = timer.time()
        seq += 1

        # Read sensor data, map it to signals, translate to wheel values
        signals = translate_signals(read_signals())

        # Send signals over bluetooth
        signals["seq"] = seq
        sensor_mbox.send(encode(signals))

        # Distance check
        us_distance = signals["us_front_distance_mm"]
        if us_distance < STOP_DIST:
            # Emergency stop
            stop_car()
            ev3.screen.print("STOP: obstacle")
            break
        elif us_distance < SLOW_DIST:
            # Slow down
            speed = ramp_up(speed, SLOW_SPEED)
        else:
            # Normal driving speed
            speed = ramp_up(speed, CRUISE_SPEED)
        drive(speed)

        # Wait for steering command coming in
        cmd = wait_for_command(seq)

        # Read and translate + execute steering command
        if cmd in STEER_ANGLES:
            steer_to(STEER_ANGLES[cmd])
        else:
            # "STOP", unknown command, or no reply (timeout) -> fail safe
            stop_car()
            ev3.screen.print("STOP: cmd=%s" % cmd)
            break

        # Wait for 200ms (minus the time this loop already took)
        wait(max(0, LOOP_MS - (timer.time() - loop_start)))
finally:
    stop_car()
    steer_to(0)
    wait(500)