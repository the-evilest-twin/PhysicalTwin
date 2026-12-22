#!/usr/bin/env python3
"""PC side of the EV3 car: Bluetooth <-> backend (REST API).

Run code on the EV3 FIRST, then start this.
Needs Python 3.10+ on Windows and: pip install requests
"""

import os
import queue
import threading
import time

import requests
from pybricks.messaging import BluetoothMailboxClient, TextMailbox

# This is the ADDRESS of the EV3, find it through:
# open Device Manager, expand Bluetooth, right-click the device, select Properties > Details, and pick Bluetooth Device Address
EV3_ADDRESS = "78:DB:2F:1C:47:76"

# Local backend by default. For the online one, set it before starting:
BACKEND_URL = os.environ.get("BACKEND_URL", "https://backend-rrs9.onrender.com")
# BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

BATCH_SIZE = 5              # states per POST /pt/state
BATCH_MAX_WAIT_S = 0.5      # send a smaller batch if it waits longer than this
ACTION_POLL_S = 0.1         # how often to ask the backend for new actions
DEFAULT_COMMAND = "STRAIGHT"  # command until the backend sends one

# Backend command (contracts/action.py) -> command the EV3 understands
COMMANDS = {
    "0": "STRAIGHT",
    "1": "LEFT",
    "2": "RIGHT",
    "3": "STOP",
}

# Fields of the State contract (backend: contracts/state.py), in order
STATE_FIELDS = [
    "timestamp_ms",
    "sequence_id",
    "us_front_distance_mm",
    "motor_rl_speed_deg_s",
    "motor_rl_angle_deg",
    "motor_rr_speed_deg_s",
    "motor_rr_angle_deg",
    "motor_steer_speed_deg_s",
    "motor_steer_angle_deg",
    "ir_proximity_pct",
    "gyro_yaw_rate_deg_s",
    "gyro_yaw_angle_deg",
]

MISSING_SIGNAL_DEFAULTS = {
    "ir_proximity_pct": 0,
    "gyro_yaw_rate_deg_s": 0,
    "gyro_yaw_angle_deg": 0,
}

US_DISTANCE_MIN_MM = 30     # contract range for the ultrasonic sensor
US_DISTANCE_MAX_MM = 2500   # the sensor sends 2550 when nothing is in range

state_queue = queue.Queue()         # states waiting to be sent to the backend
current_command = DEFAULT_COMMAND   # newest command from the backend
command_lock = threading.Lock()
start_time = time.monotonic()


def decode(text):
    """Turns "key=value,key=value" from the EV3 into a dict of ints."""
    signals = {}
    for part in text.split(","):
        if "=" in part:
            key, value = part.split("=", 1)
            signals[key] = int(value)
    return signals


def to_state(signals):
    """Maps the EV3 signals to the State contract of the backend."""
    state = dict(MISSING_SIGNAL_DEFAULTS)
    state.update(signals)

    state["sequence_id"] = signals["seq"]
    state["timestamp_ms"] = int(time.time() * 1000)

    distance = state["us_front_distance_mm"]
    state["us_front_distance_mm"] = max(US_DISTANCE_MIN_MM, min(distance, US_DISTANCE_MAX_MM))
    return {field: state[field] for field in STATE_FIELDS}


def send_states(session):
    """Thread 1: sends the queued states to the backend in batches."""
    batch = []
    batch_started = 0.0
    while True:
        try:
            state = state_queue.get(timeout=0.1)
            if not batch:
                batch_started = time.monotonic()
            batch.append(state)
        except queue.Empty:
            pass

        batch_full = len(batch) >= BATCH_SIZE
        batch_old = batch and time.monotonic() - batch_started >= BATCH_MAX_WAIT_S
        if not (batch_full or batch_old):
            continue

        try:
            reply = session.post(BACKEND_URL + "/pt/state", json=batch, timeout=5)
            if reply.status_code == 200:
                print("[backend] sent %d states" % len(batch))
            else:
                print("[backend] rejected states (%d): %s" % (reply.status_code, reply.text))
        except requests.RequestException as error:
            print("[backend] not reachable, %d states lost: %s" % (len(batch), error))
        batch = []


def poll_actions(session):
    """Thread 2: asks the backend for new actions and keeps the newest command."""
    global current_command
    while True:
        try:
            actions = session.get(BACKEND_URL + "/pt/action", timeout=2).json()
            if actions:
                newest = COMMANDS.get(actions[-1]["command"], "STOP")
                with command_lock:
                    if newest != current_command:
                        print("[backend] new command:", newest)
                    current_command = newest
        except (requests.RequestException, ValueError, KeyError, TypeError) as error:
            print("[backend] could not get actions:", error)
        time.sleep(ACTION_POLL_S)


def main():
    session = requests.Session()

    client = BluetoothMailboxClient()
    sensor_mbox = TextMailbox("sensors", client)    # EV3 -> PC
    cmd_mbox = TextMailbox("steering", client)      # PC -> EV3

    print("Connecting to the EV3...")
    client.connect(EV3_ADDRESS)
    time.sleep(1)
    print("Connected. Backend:", BACKEND_URL)

    threading.Thread(target=send_states, args=(session,), daemon=True).start()
    threading.Thread(target=poll_actions, args=(session,), daemon=True).start()

    while True:
        sensor_mbox.wait_new()
        message = sensor_mbox.read()
        try:
            signals = decode(message)
            seq = signals["seq"]
        except (ValueError, KeyError):
            print("[ev3] could not read message:", message)
            continue

        try:
            state_queue.put(to_state(signals))
        except KeyError as error:
            print("[ev3] signal missing, state not sent:", error)

        with command_lock:
            command = current_command

        cmd_mbox.send("seq=%d,cmd=%s" % (seq, command))


if __name__ == "__main__":
    main()