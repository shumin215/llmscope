# LLM Inference Memory Access Pattern Analyzer

Planning repository for a browser-based environment that correlates local LLM
inference activity from model layers down to GPU memory and cache statistics.

The first implementation target is PyTorch and Hugging Face Transformers on
WSL2 Linux using a local NVIDIA GeForce GTX 1660 SUPER with 6 GiB VRAM.

## Current Status

This repository contains the requirements, architecture, research notes, and
test plan. Implementation is intentionally deferred until development moves to
WSL2.

## Planning Documents

- [Requirements](.omx/specs/deep-interview-llm-inference-memory-access-pattern.md)
- [Product requirements](.omx/plans/prd-llm-inference-memory-access-pattern.md)
- [Implementation plan](.omx/plans/implementation-plan-llm-inference-memory-access-pattern.md)
- [Test specification](.omx/plans/test-spec-llm-inference-memory-access-pattern.md)
- [Architecture](docs/architecture.md)
- [Research notes](docs/research-notes.md)

## V1 Boundary

V1 collects local inference profiles, preserves raw profiler artifacts, joins
equivalent multi-pass runs as correlated evidence, and visualizes bottleneck
candidates for human analysis. It does not train models, automatically optimize
code, support distributed inference, or claim exact causality across profiling
passes.
