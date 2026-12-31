from datetime import datetime, timedelta, timezone
import tempfile
import unittest
from pathlib import Path

from .dialogue import Dialogue
from .engine import HeartbeatEngine
from .state import StateStore


class HeartbeatTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "state.json"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_state_round_trip(self):
        engine = HeartbeatEngine(StateStore(self.path))
        engine.observe("我喜欢和Ladon一起刷B站")
        loaded = HeartbeatEngine(StateStore(self.path))
        self.assertEqual(loaded.state.memories[0].text, "我喜欢和Ladon一起刷B站")
        self.assertEqual(loaded.state.pulse_count, 1)


    def test_check_in_after_quiet_period(self):
        engine = HeartbeatEngine(StateStore(self.path))
        engine.add_commitment("继续完善 HEARTBEAT")
        engine.state.last_interaction = (datetime.now(timezone.utc) - timedelta(hours=13)).isoformat()
        self.assertIn("继续完善 HEARTBEAT", engine.check_in())


    def test_dialogue_uses_state(self):
        engine = HeartbeatEngine(StateStore(self.path))
        reply = Dialogue(engine).reply("我喜欢这个项目")
        self.assertIn("HEARTBEAT", reply)
        self.assertEqual(engine.state.mood, "bright")


if __name__ == "__main__":
    unittest.main()
