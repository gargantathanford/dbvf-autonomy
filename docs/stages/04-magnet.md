# Stage 4: set_magnet.py (Engage/Release)

## Goal 
The companion computer engages and releases the Zubax FluxGrip FG01MA through PX4. 
The magnet state must hold after disarm. 

## Files
- `dbvf/set_magnet.py`: `set_magnet()`, `run()`, `main()`.
- `tests/test_set_magnet.py` : engage/release values, PWM map. 

## Design
| Step | What happens | Source |
|---|---|---|
| 1 | `action.set_actuator(1, value)`, value -1..+1 | MAVSDK v4.0.6 `action_impl.cpp` |
| 2 | MAVLink `MAV_CMD_DO_SET_ACTUATOR` (187), param1 = value, param2-6 NaN, param7 = 0 | MAVSDK v4.0.6 `action_impl.cpp` |
| 3 | PX4 sets "Peripheral via Actuator Set 1" | PX4 release/1.18 `FunctionActuatorSet.hpp` |
| 4 | -1 -> min 1000 us (release), +1 -> max 1800 us (engage) | PX4 release/1.18 `mixer_module.cpp` |
| 5 | `COM_PREARM_MODE` = Always: output kept while disarmed. Motors never run in prearm. | PX4 release/1.18 `Commander.cpp`, `FunctionMotors.hpp` |

PX4 accepts `DO_SET_ACTUATOR` even with no output mapped, so only a measurement proves the output.

## PX4 setup (bench)
| Item | Value |
|---|---|
| Output | <AUX n> |
| Function | Peripheral via Actuator Set 1 |
| Disarmed / Min / Max | 1000 / 1000 / 1800 us |
| Group rate | 50 Hz |
| `COM_PREARM_MODE` | Always |

## Unit tests
19 passed.

## SITL smoke test
```
ENGAGE: PX4 accepted actuator set 1 = +1.0. Expect 1800 us at the magnet.
RELEASE: PX4 accepted actuator set 1 = -1.0. Expect 1000 us at the magnet.
FAILED: No autopilot foundon udpin://0.0.0.0:14540 within 2.0 s
```

## Bench Test (props off, Cube on USB)
URL: `serial:///dev/cu.usbmodem<XXXX>:115200`

| # | Action | Expected | Measured | Magnet |
|---|---|---|---|---|
| 1 | After boot | 1000 us | <…> | <released> |
| 2 | `engage` | 1800 us | <…> | <holds part> |
| 3 | `release` | 1000 us | <…> | <drops part> |
| 4 | `engage`, arm, disarm | 1800 us | <…> | <still holds> |
| 5 | `release` | 1000 us | <…> | <drops part> |

## Not done (v0)
- 2300 us force magnetization: not used.
- Pi-to-Cube link (TELEM2 UART): next hardware step. The URL changes to `serial:///dev/serial0:57600`.