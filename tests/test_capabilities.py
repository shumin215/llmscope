from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from llmscope import capabilities


def completed(command: list[str], stdout: str = "", returncode: int = 0):
    return subprocess.CompletedProcess(command, returncode, stdout=stdout, stderr="")


class CapabilityReportTests(unittest.TestCase):
    def test_parse_nvidia_smi_rows(self):
        rows = capabilities._parse_nvidia_smi_rows(
            "NVIDIA GeForce GTX 1660 SUPER, 6144 MiB, 7.5, 591.86\n"
        )

        self.assertEqual(
            rows,
            [
                {
                    "name": "NVIDIA GeForce GTX 1660 SUPER",
                    "memory_total": "6144 MiB",
                    "compute_capability": "7.5",
                    "driver_version": "591.86",
                }
            ],
        )

    @patch.object(capabilities, "_probe_torch")
    @patch.object(capabilities, "_package_version")
    @patch.object(capabilities, "_is_wsl", return_value=True)
    def test_collect_report_marks_missing_torch_as_blocked(
        self,
        _is_wsl,
        package_version,
        probe_torch,
    ):
        probe_torch.return_value = {
            "status": "unavailable",
            "reason": "package_not_installed",
        }
        package_version.return_value = {
            "status": "unavailable",
            "reason": "package_not_installed",
        }

        def which(name: str) -> str | None:
            return f"/usr/bin/{name}" if name == "nvidia-smi" else None

        def run(command):
            return completed(
                list(command),
                "NVIDIA GeForce GTX 1660 SUPER, 6144 MiB, 7.5, 591.86\n",
            )

        report = capabilities.collect_report(run_command=run, which=which)

        self.assertEqual(report["gpu"]["status"], "available")
        self.assertEqual(report["assessment"]["status"], "blocked")
        self.assertIn("torch_cuda_available", report["assessment"]["missing_required"])
        self.assertEqual(report["tools"]["nsys"]["status"], "unavailable")

    def test_main_writes_report_and_strict_mode_fails_when_blocked(self):
        report = {"assessment": {"status": "blocked"}}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "capabilities.json"
            with patch.object(capabilities, "collect_report", return_value=report):
                exit_code = capabilities.main(["--strict", "--output", str(output)])

            self.assertEqual(exit_code, 1)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), report)


if __name__ == "__main__":
    unittest.main()
