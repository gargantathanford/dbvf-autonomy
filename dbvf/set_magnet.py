"""Engage/release magnet through PX4 with Actuator Set 1"""

import argparse
import asyncio

from mavsdk.asyncio.plugins.action import ActionAsync, ActionError

from dbvf.link import SITL_URL, connect, make_mavsdk, make_plugins

# MAVSDK index 1 -> MAV_CMD_DO_SET_ACTUATOR param1 -> PX4 "Peripheral via Actuator Set 1"
MAGNET_ACTUATOR_INDEX = 1

# PX4 maps -1. .+1 linearly to the output's min. .max PWM (Actuatos page: min 1000, max 1800).
ENGAGE = 1.0
RELEASE = -1.0
EXPECTED_PWM_US = {ENGAGE: 1800, RELEASE: 1000}

async def set_magnet(action: ActionAsync, engaged: bool) -> float:
    """Send magnet command and return value sent. Raise ActionError if the command fails."""
    value = ENGAGE if engaged else RELEASE
    await action.set_actuator(MAGNET_ACTUATOR_INDEX, value)
    return value

async def run (url: str, timeout_s: float, engaged: bool) -> None: 
    """Connect, send on magnet command, and report it."""
    async with make_mavsdk() as mavsdk:
        drone = await connect(mavsdk, url, timeout_s)
        plugins = make_plugins(drone)
        value = await set_magnet(plugins.action, engaged)
        word = "ENGAGE" if engaged else "RELEASE"
        print(f"{word}: PX4 accepted actuator set 1 = {value:+.1f}. Expect {EXPECTED_PWM_US[value]} us at the magnet.")
        
def main() -> None:
        """Read the terminal options and send one magnet command."""
        parser = argparse.ArgumentParser(description="Engage or release the FluxGrip magnet.")
        parser.add_argument("state", choices=["engage", "release"], help="magnet state to command")
        parser.add_argument("--url", default=SITL_URL, help="MAVSDK connection URL")
        parser.add_argument("--timeout", type=float, default=10.0, help="seconds to wait for the autopilot")
        args = parser.parse_args()
        try:
            asyncio.run(run(args.url, args.timeout, args.state == "engage"))
        except (TimeoutError, ActionError) as error:
            print(f"FAILED: {error}")
            raise SystemExit(1)


if __name__ == "__main__":
    main()