"""
The EV3 acts as a server, the pc as a client.
Run this FIRST on the EV3, then run pc code on the PC.
"""

#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.tools import wait
from pybricks.messaging import BluetoothMailboxServer, TextMailbox

ev3 = EV3Brick()

server = BluetoothMailboxServer()
mbox = TextMailbox("test", server)

ev3.screen.print("waiting...")
server.wait_for_connection()
ev3.screen.print("connected")
ev3.speaker.beep()

while True:
    mbox.wait()
    msg = mbox.read()
    ev3.screen.print(msg)
    mbox.send("echo: " + msg)