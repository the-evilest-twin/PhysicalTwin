#!/usr/bin/env python3
"""PC side of the EV3 car: Bluetooth <-> backend (REST API).

Run code on the EV3 FIRST, then start this.
Needs Python 3.10+ on Windows and: pip install requests
"""

# TODO: Implement the REST API backend and uncomment the requests lines below.

import time
#import requests
from pybricks.messaging import BluetoothMailboxClient, TextMailbox

# This is the ADDRESS of the EV3, find it through:
# open Device Manager, expand Bluetooth, right-click the device, select Properties > Details, and pick Bluetooth Device Address
EV3_ADDRESS = "12:34:56:78:90:AB"
EV3_ADDRESS = "78:DB:2F:1C:47:76"

#TODO: replace with actual backend URL
BACKEND_URL = "http://localhost:8000"

client = BluetoothMailboxClient()
sensor_mbox = TextMailbox("sensors", client)    # EV3 -> PC
cmd_mbox = TextMailbox("steering", client)      # PC -> EV3

print("Connecting to the EV3...")
client.connect(EV3_ADDRESS)
time.sleep(1)           # let the connection thread register itself
print("Connected.")

while True:
    # 1. Receive sensor signals from the EV3
    sensor_mbox.wait_new()
    message = sensor_mbox.read()
    signals = {}
    for part in message.split(","):
        key, value = part.split("=")
        signals[key] = int(value)
    print(message)

    # 2. Forward the signals to the backend through REST API
    # requests.post(BACKEND_URL + "/signals", json=signals)

    # 3. Receive the steering command from the backend through REST API
    # reply = requests.get(BACKEND_URL + "/command", params={"seq": signals["seq"]})
    # command = reply.json()["cmd"]    # STRAIGHT / LEFT / RIGHT / STOP
    command = "LEFT"  # Placeholder, replace with actual command from backend

    # 4. Send the steering command back to the EV3
    cmd_mbox.send("seq=%d,cmd=%s" % (signals["seq"], command))