"""Inspect whether the local WSL2 environment can run LLMScope experiments."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
from collections.abc import Callable, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1"
TOOL_VERSION_ARGUMENTS = {
    "nvidia-smi": [
        "--query-gpu=name,memory.total,compute_cap,driver_version",
        "--format=csv,noheader",
    ],
    "nsys": ["--version"],
    "ncu": ["--version"],
    "nvcc": ["--version"],
}

CommandRunner = Callable[[Sequence[str]], subprocess.CompletedProcess[str]]
Which = Callable[[str], str | None]


def _run_command(command: Sequence[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        capture_output=True,
        check=False,
        text=True,
        timeout=15,
    )


def _read_os_release(path: Path = Path("/etc/os-release")) -> dict[str, str]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {}

    values: dict[str, str] = {}
    for line in lines:
        if "=" not in line or line.startswith("#"):
            continue
        key, value = line.split("=", 1)
        values[key.lower()] = value.strip().strip('"')
    return values


def _is_wsl() -> bool:
    release = platform.release().lower()
    return "microsoft" in release or bool(os.environ.get("WSL_INTEROP"))


def _first_output_line(result: subprocess.CompletedProcess[str]) -> str | None:
    output = result.stdout.strip() or result.stderr.strip()
    return output.splitlines()[0] if output else None


def _probe_tool(
    name: str,
    *,
    run_command: CommandRunner = _run_command,
    which: Which = shutil.which,
) -> dict[str, Any]:
    path = which(name)
    if path is None:
        return {
            "status": "unavailable",
            "reason": "not_found_on_path",
        }

    try:
        result = run_command([path, *TOOL_VERSION_ARGUMENTS[name]])
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "status": "unavailable",
            "path": path,
            "reason": "command_failed",
            "detail": str(exc),
        }

    if result.returncode != 0:
        return {
            "status": "unavailable",
            "path": path,
            "reason": "nonzero_exit",
            "returncode": result.returncode,
            "detail": _first_output_line(result),
        }

    return {
        "status": "available",
        "path": path,
        "version_output": _first_output_line(result),
    }


def _parse_nvidia_smi_rows(output: str) -> list[dict[str, str]]:
    gpus = []
    for row in output.splitlines():
        values = [value.strip() for value in row.split(",")]
        if len(values) != 4:
            continue
        gpus.append(
            {
                "name": values[0],
                "memory_total": values[1],
                "compute_capability": values[2],
                "driver_version": values[3],
            }
        )
    return gpus


def _probe_gpus(
    nvidia_smi: dict[str, Any],
    *,
    run_command: CommandRunner = _run_command,
) -> dict[str, Any]:
    if nvidia_smi["status"] != "available":
        return {
            "status": "unavailable",
            "reason": "nvidia_smi_unavailable",
            "devices": [],
        }

    command = [
        nvidia_smi["path"],
        "--query-gpu=name,memory.total,compute_cap,driver_version",
        "--format=csv,noheader",
    ]
    try:
        result = run_command(command)
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "status": "unavailable",
            "reason": "query_failed",
            "detail": str(exc),
            "devices": [],
        }

    devices = _parse_nvidia_smi_rows(result.stdout) if result.returncode == 0 else []
    if not devices:
        return {
            "status": "unavailable",
            "reason": "no_queryable_devices",
            "detail": _first_output_line(result),
            "devices": [],
        }
    return {"status": "available", "devices": devices}


def _package_version(name: str) -> dict[str, str]:
    try:
        return {
            "status": "available",
            "version": importlib.metadata.version(name),
        }
    except importlib.metadata.PackageNotFoundError:
        return {
            "status": "unavailable",
            "reason": "package_not_installed",
        }


def _probe_torch() -> dict[str, Any]:
    package = _package_version("torch")
    if package["status"] != "available":
        return package

    try:
        import torch

        cuda_available = torch.cuda.is_available()
        devices = []
        if cuda_available:
            for index in range(torch.cuda.device_count()):
                properties = torch.cuda.get_device_properties(index)
                devices.append(
                    {
                        "index": index,
                        "name": properties.name,
                        "compute_capability": f"{properties.major}.{properties.minor}",
                        "memory_total_bytes": properties.total_memory,
                    }
                )
        return {
            **package,
            "cuda_available": cuda_available,
            "cuda_version": torch.version.cuda,
            "devices": devices,
        }
    except Exception as exc:
        return {
            **package,
            "status": "unavailable",
            "reason": "import_or_cuda_probe_failed",
            "detail": str(exc),
        }


def _assess(report: dict[str, Any]) -> dict[str, Any]:
    checks = {
        "wsl2": report["environment"]["wsl2"],
        "gpu_visible": report["gpu"]["status"] == "available",
        "torch_installed": report["python_packages"]["torch"]["status"] == "available",
        "torch_cuda_available": report["python_packages"]["torch"].get("cuda_available", False),
    }
    missing = [name for name, passed in checks.items() if not passed]
    if missing:
        status = "blocked"
    elif (
        report["tools"]["nsys"]["status"] != "available"
        or report["tools"]["ncu"]["status"] != "available"
    ):
        status = "degraded"
    else:
        status = "ready"
    return {
        "status": status,
        "required_checks": checks,
        "missing_required": missing,
    }


def collect_report(
    *,
    run_command: CommandRunner = _run_command,
    which: Which = shutil.which,
) -> dict[str, Any]:
    os_release = _read_os_release()
    tools = {
        name: _probe_tool(name, run_command=run_command, which=which)
        for name in TOOL_VERSION_ARGUMENTS
    }
    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "wsl2": _is_wsl(),
            "kernel": platform.release(),
            "os": {
                "name": os_release.get("pretty_name", platform.platform()),
                "id": os_release.get("id"),
                "version_id": os_release.get("version_id"),
            },
            "python": {
                "version": platform.python_version(),
                "executable": sys.executable,
            },
        },
        "tools": tools,
        "gpu": _probe_gpus(tools["nvidia-smi"], run_command=run_command),
        "python_packages": {
            "torch": _probe_torch(),
            "transformers": _package_version("transformers"),
        },
    }
    report["assessment"] = _assess(report)
    return report


def _write_report(report: dict[str, Any], output: Path | None) -> None:
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if output is None:
        sys.stdout.write(rendered)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Report whether this WSL2 environment can run LLMScope experiments."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Write the JSON report to this path instead of stdout.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with status 1 unless required inference capabilities are ready.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    report = collect_report()
    _write_report(report, args.output)
    if args.strict and report["assessment"]["status"] == "blocked":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
