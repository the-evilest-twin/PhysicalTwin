# Physical Twin - Signal Interface Specification

**Version:** 0.1  
**Status:** Proposed  
**Platform:** LEGO Mindstorms EV3  
**Software:** Pybricks MicroPython 2.0


## 0. Behavior
![Behavior Image](docs/PhysicalTwinBehavior.png)

## 1. Naming Convention

All signals shall use `snake_case`.

Format: `component_location_quantity_unit`

Abbreviations:
- `rl`: Rear left
- `rr`: Rear right
- `steer`: Steering motor
- `us`: Ultrasonic sensor
- `ir`: Infrared sensor
- `gyro`: Gyroscope
- `cmd`: Control command

## 2. Telemetry Signals

| Component | Signal Name | Unit | Type |
|---|---|---|---|
| Ultrasonic | `us_front_distance_mm` | mm | int |
| Motor RL | `motor_rl_speed_deg_s` | deg/s | int |
| Motor RL | `motor_rl_angle_deg` | deg | int |
| Motor RR | `motor_rr_speed_deg_s` | deg/s | int |
| Motor RR | `motor_rr_angle_deg` | deg | int |
| Motor Steer | `motor_steer_speed_deg_s` | deg/s | int |
| Motor Steer | `motor_steer_angle_deg` | deg | int |
| Proximity | `ir_proximity_pct` | % relative | int |
| Gyroscope | `gyro_yaw_rate_deg_s` | deg/s | int |
| Gyroscope | `gyro_yaw_angle_deg` | deg | int |

## 3. Signal Specifications

| Component | Range / Resolution |
|---|---|
| Ultrasonic | 30-2500 mm |
| Motor angle | 1 deg encoder resolution |
| Motor speed | 1 deg/s output granularity |
| Proximity | 0-100 relative |
| Gyroscope | Refer to device specifications |

## 4. Communication

- Transport: Bluetooth Classic
- Communication: Bidirectional
- Telemetry frequency: 20 Hz (proposed)
- Command frequency: 20 Hz (proposed)
- Message format: JSON (proposed)

Each telemetry packet shall include:
- `timestamp_ms`
- `sequence_id`

## 5. Signal Interpretation

- Motor measurements refer to motor output shafts, unless gear compensation is configured.
- Steering motor angle is not the wheel steering angle.
- Ultrasonic measurements use millimetres.
- Infrared proximity is a relative measurement.
- Gyroscope angle is relative to its reference position.
- Positive rotation directions shall be defined during hardware calibration.

## 6. References

- [Pybricks EV3 Devices](https://pybricks.com/ev3-micropython/ev3devices.html)
- [Pybricks Signals and Units](https://pybricks.com/ev3-micropython/signaltypes.html)
- [PEP 8 - Style Guide for Python Code](https://peps.python.org/pep-0008/)
