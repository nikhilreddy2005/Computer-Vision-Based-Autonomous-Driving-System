import io
import tempfile
import unittest
from pathlib import Path

from telemetry import FIELDS, record, summarize


class TelemetryTests(unittest.TestCase):
    def test_example(self):
        with Path(__file__).with_name("example.csv").open() as stream:
            result = summarize(stream)
        self.assertEqual(result["frames_by_state"], {"DRIVE": 1, "FOLLOW": 1, "STOP": 2})
        self.assertEqual([t["frame"] for t in result["transitions"]], [1, 2])
        self.assertEqual(result["moving_stop_frames"], 1)
        self.assertEqual(result["mean_absolute_speed_error_kph"], 6.5)
        self.assertEqual(result["max_steering_step_deg"], 4)

    def test_record(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "run.csv"
            with record(path) as log:
                log(0, "STOP", 0, 0, 0)
            with path.open() as stream:
                self.assertEqual(summarize(stream)["transitions"], [])

    def test_invalid(self):
        for data in ("", "0,STOP,0,nan,1", "0,GO,1,1,1", "0,STOP,0,0",
                     "1,STOP,0,0,0\n1,STOP,0,0,0"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                summarize(io.StringIO(",".join(FIELDS) + "\n" + data))
