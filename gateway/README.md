# Gateway

Connects the car to the backend. It reads the EV3 data over Bluetooth, sends it to the backend, and passes the backend's steering command back to the car.

## How to run

1. Pair the EV3 with your laptop (pair only, don't connect).
2. Put the EV3's Bluetooth address in `EV3_ADDRESS` in `gateway.py`.
3. Start `ev3/main.py` on the EV3 and wait for "waiting for PC...".
4. In this folder, run:
   ```
   uv run --with requests gateway.py
   ```

If it works you'll see `[backend] sent N states`.

It uses the online backend by default. For a local one, run `$env:BACKEND_URL = "http://localhost:8000"` first.

Note: IR and gyro values are sent as 0 for now, since the car doesn't measure them yet.