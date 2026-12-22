"""
For this script to run properly, it is essential to have
the "pybricks" folder included in the project.
"""

import time
from pybricks.messaging import BluetoothMailboxClient, TextMailbox

# This is the ADDRESS of the EV3, find it through:
# open Device Manager, expand Bluetooth, right-click the device, select Properties > Details, and pick Bluetooth Device Address
SERVER = "12:34:56:78:90:AB"

client = BluetoothMailboxClient()
mbox = TextMailbox("test", client)

print("connecting...")
client.connect(SERVER)
print("connected")

import threading, time

time.sleep(1)   # let the connection register

def listen():
    while True:
        mbox.wait()
        print("\nEV3:", mbox.read())

threading.Thread(target=listen, daemon=True).start()

while True:
    text = input("> ")
    mbox.send(text)