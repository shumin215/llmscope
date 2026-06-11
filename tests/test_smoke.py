from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from llmscope import smoke


class SmokeTestCliTests(unittest.TestCase):
    def test_main_writes_success_report(self):
        report = {"status": "passed"}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "smoke.json"
            with patch.object(smoke, "run_smoke", return_value=report):
                exit_code = smoke.main(["--output", str(output)])

            self.assertEqual(exit_code, 0)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), report)

    def test_main_preserves_failure_as_report(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "smoke.json"
            with patch.object(smoke, "run_smoke", side_effect=RuntimeError("CUDA unavailable")):
                exit_code = smoke.main(["--output", str(output)])

            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 1)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["error"]["type"], "RuntimeError")


if __name__ == "__main__":
    unittest.main()
