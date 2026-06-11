# LLMScope

Planning repository for a browser-based environment that correlates local LLM
inference activity from model layers down to GPU memory and cache statistics.

The first implementation target is PyTorch and Hugging Face Transformers on
WSL2 Linux using a local NVIDIA GeForce GTX 1660 SUPER with 6 GiB VRAM.

## Current Status

Phase 0 implementation has started in WSL2. The repository includes a
dependency-free capability report CLI that checks the WSL environment, GPU
visibility, PyTorch CUDA access, and NVIDIA profiling tools before experiments
are allowed to run.

## Quick Start

Install `uv`, create the locked project environment, and run the capability
gate:

```bash
curl -LsSf https://astral.sh/uv/0.11.20/install.sh | sh
source "$HOME/.local/bin/env"
uv sync
uv run llmscope-capabilities --output artifacts/capabilities/local.json
uv run llmscope-capabilities --strict
uv run llmscope-smoke --output artifacts/smoke/reference.json
```

The non-strict command always writes an actionable report. The strict command
returns a nonzero exit status until WSL2, the GPU, and PyTorch CUDA access are
ready. Nsight Systems and Nsight Compute may remain unavailable in degraded
mode while their WSL2 installation is completed.

See [WSL2 setup](docs/wsl2-setup.md) for the expected report and verification
commands.

## Planning Documents

- [Requirements](.omx/specs/deep-interview-llm-inference-memory-access-pattern.md)
- [Product requirements](.omx/plans/prd-llm-inference-memory-access-pattern.md)
- [Implementation plan](.omx/plans/implementation-plan-llm-inference-memory-access-pattern.md)
- [Test specification](.omx/plans/test-spec-llm-inference-memory-access-pattern.md)
- [Architecture](docs/architecture.md)
- [Research notes](docs/research-notes.md)
- [WSL2 setup](docs/wsl2-setup.md)

## V1 Boundary

V1 collects local inference profiles, preserves raw profiler artifacts, joins
equivalent multi-pass runs as correlated evidence, and visualizes bottleneck
candidates for human analysis. It does not train models, automatically optimize
code, support distributed inference, or claim exact causality across profiling
passes.
