# PRD: LLM Inference Memory Access Pattern Analyzer

## Problem

LLM inference behavior is visible through separate tools at separate layers.
Model developers can inspect model modules and PyTorch operators, while GPU
profilers expose kernels, memory traffic, cache hit rates, and bandwidth. The
separate outputs make it difficult to determine which high-level inference
activity is associated with a likely memory-system bottleneck.

## Product Goal

Provide a local, browser-accessible analysis environment that lets a human
analyst navigate from an inference request or token interval through model
layers, PyTorch operators, CUDA kernels, and GPU memory/cache/bandwidth
statistics, then inspect ranked bottleneck candidates and their evidence.

## Target User

A performance researcher or developer studying LLM inference on a local,
resource-constrained NVIDIA GPU.

## V1 Reference Environment

- WSL2 Linux, with a distro still to be installed
- NVIDIA GeForce GTX 1660 SUPER, 6 GiB VRAM, compute capability 7.5
- PyTorch and Hugging Face Transformers
- Reference workload candidate: `Qwen/Qwen2.5-0.5B-Instruct`
- Browser UI accessed locally

The reference workload is provisional until a WSL2 smoke test confirms memory
fit, supported dtype, and stable profiling behavior.

## Core User Journey

1. The analyst selects a predefined experiment configuration.
2. The collector runs warm-up and repeated inference under multiple profiling
   passes.
3. The ingestion pipeline preserves raw artifacts and normalizes observations.
4. The correlation engine links observations using experiment identity,
   explicit NVTX ranges, names, order, and stable workload parameters.
5. The web UI opens an experiment overview.
6. The analyst drills from request and token phases into layers, operators, and
   kernels.
7. The analyst inspects memory traffic, cache, bandwidth, duration, allocation,
   and confidence evidence.
8. The analyst identifies a likely bottleneck candidate without the product
   claiming automatic proof or optimization.

## Functional Requirements

### Experiment Definition

- Record model revision, prompt, token counts, seed, dtype, device, software
  versions, GPU identity, warm-up count, measured iteration count, and profiler
  pass.
- Generate stable `experiment_id`, `condition_id`, `run_id`, and `pass_id`
  identifiers.
- Refuse correlation when required condition fields differ.

### Instrumentation and Collection

- Add explicit ranges for request, prefill, decode step, model layer, and
  selected submodule boundaries.
- Collect PyTorch CPU/CUDA operator timing, shapes when useful, allocation
  timeline, and raw traces.
- Collect CUDA API/kernel timeline data through Nsight Systems.
- Collect selected per-kernel memory workload and cache metrics through Nsight
  Compute when supported.
- Emit an explicit capability report for unavailable tools and metrics.
- Keep raw profiler output immutable.

### Normalization and Correlation

- Normalize events, ranges, operators, kernels, allocations, metrics, and
  evidence links into a documented schema.
- Distinguish `observed`, `derived`, and `inferred` records.
- Distinguish `exact_within_run` links from `correlated_across_runs` links.
- Attach confidence, method, and rationale to every correlated or inferred
  relationship.

### Analysis

- Calculate phase and entity duration contributions.
- Calculate or surface memory traffic, achieved bandwidth, cache hit rates,
  arithmetic intensity, occupancy, and allocation pressure when available.
- Rank bottleneck candidates using transparent heuristics.
- Never fabricate an unavailable metric.

### Web Visualization

- Experiment overview with environment and capability summary.
- Hierarchical timeline from request/token phase to layer/operator/kernel.
- Linked tables with filtering, sorting, and selection synchronization.
- Memory and cache metric views.
- Bottleneck candidate table with evidence type, confidence, and rationale.
- Raw artifact and provenance links.

## Non-functional Requirements

- Reproducible experiment conditions and deterministic metadata.
- Local-first operation without remote services.
- Raw artifacts separated from normalized analytical data.
- Graceful degradation when WSL2 or the GPU does not expose a metric.
- Tests run without requiring a GPU wherever practical; GPU integration tests
  are separately marked.
- Documentation identifies profiling overhead and correlation limitations.

## Non-goals

- Training, fine-tuning, or model-quality evaluation
- Automatic optimization or code rewriting
- llama.cpp, server GPU, distributed, remote, or multi-GPU support
- Server/public trace import
- Native Windows profiling
- Models that cannot execute locally
- Exact causal claims across separate profiling passes

## Acceptance Criteria

- A documented WSL2 command executes the reference inference workload.
- Every observable target layer is represented or explicitly reported
  unavailable.
- Multi-pass results are joined only under equivalent conditions and are
  visibly labeled as correlated.
- The browser UI provides linked graphs and tables.
- Ranked bottleneck candidates expose metrics, provenance, evidence type, and
  confidence.
- A human can identify at least one likely cache or bandwidth bottleneck from
  the reference experiment.

## Milestones

1. WSL2 capability gate and reference workload smoke test
2. Canonical experiment contract and PyTorch instrumentation
3. Nsight Systems and Nsight Compute collection passes
4. Normalization, correlation, and evidence model
5. Read-only analysis API and browser UI
6. Reproducible reference experiment and validation report

## Stop Conditions

V1 is complete when all acceptance criteria pass on the reference environment,
or when a documented hardware/tool limitation makes a metric unavailable and
the product reports that limitation correctly.
