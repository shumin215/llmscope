# WSL2 Setup and Capability Gate

This document covers the Phase 0 environment gate for LLMScope. Do not begin a
reference experiment until the strict capability check passes.

## Supported Baseline

- WSL2 Linux
- Python 3.11 through 3.14
- NVIDIA GPU visible through the WSL driver bridge
- PyTorch with `torch.cuda.is_available()` returning `true`

Nsight Systems and Nsight Compute are tracked separately. Their absence places
LLMScope in degraded mode after the required inference baseline is ready.

## Bootstrap

Install the pinned `uv` release and synchronize the locked environment:

```bash
curl -LsSf https://astral.sh/uv/0.11.20/install.sh | sh
source "$HOME/.local/bin/env"
uv sync
```

The project uses the PyTorch wheel selected by the lock file. A system CUDA
toolkit and `nvcc` are not required to run a prebuilt PyTorch wheel, but they
may be needed for later profiling workflows.

## Generate a Report

```bash
uv run llmscope-capabilities --output artifacts/capabilities/local.json
```

The report preserves explicit `available` and `unavailable` states. An absent
metric or tool is never represented as a zero value.

Important fields:

- `assessment.status`: `ready`, `degraded`, or `blocked`
- `assessment.missing_required`: requirements preventing inference experiments
- `gpu.devices`: devices visible through `nvidia-smi`
- `python_packages.torch.cuda_available`: PyTorch CUDA access
- `tools.nsys` and `tools.ncu`: NVIDIA profiler CLI availability

Run the gate in strict mode before an experiment:

```bash
uv run llmscope-capabilities --strict
```

Strict mode exits with status 1 only when required inference capabilities are
blocked. Missing Nsight tools are reported as degraded capabilities so PyTorch
instrumentation work can proceed while profiler installation is resolved.

## Run the Reference Workload Smoke Test

After the strict gate passes, download and execute the provisional reference
model:

```bash
uv run llmscope-smoke --output artifacts/smoke/reference.json
```

The smoke report records the exact model revision, package and CUDA versions,
GPU name, load time, measured inference time, token counts, and peak CUDA
allocation. It performs one warm-up generation before the measured generation.

## Verify the Implementation

```bash
uv run python -m unittest discover -s tests -v
uv run python -m compileall -q src tests
```

## Current Local Finding

The initial WSL2 check on June 11, 2026 found:

- Ubuntu 26.04 under WSL2
- NVIDIA GeForce GTX 1660 SUPER, 6144 MiB, compute capability 7.5
- Windows NVIDIA driver bridge version 591.86
- `nvidia-smi` available
- Nsight Systems, Nsight Compute, and `nvcc` unavailable on `PATH`

Re-run the report after every toolchain change rather than relying on this
snapshot.
