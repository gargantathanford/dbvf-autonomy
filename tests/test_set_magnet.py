import asyncio

from dbvf.set_magnet import ENGAGE, EXPECTED_PWM_US, RELEASE, set_magnet

class FakeAction: 
    """Records instead of sending"""

    def __init__(self):
            self.calls = []

    async def set_actuator(self, index, value):
        self.calls.append((index, value))

def test_engage_sends_plus_one_on_index_1():
     action = FakeAction()
     value = asyncio.run(set_magnet(action, engaged = True))
     assert action.calls == [(1, 1.0)]
     assert value == ENGAGE

def test_release_sends_minus_one_on_index():
     action = FakeAction()
     value = asyncio.run(set_magnet(action, engaged=False))
     assert action.calls ==[(1, -1.0)]
     assert value == RELEASE

def test_expected_pwm_matches_px4_linear_map():
     # PX4 mixer_module: output = mint + (value + 1) / 2 * (max - min), min 1000, max 1800
     
     for value in (ENGAGE, RELEASE):
          assert EXPECTED_PWM_US[value] == 1000 + (value + 1) / 2 * (1800 - 1000)                     