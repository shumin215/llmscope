# Architecture

This document defines the V1 architecture for **LLMScope**.

## System Context

The system runs locally in WSL2 and serves a browser UI. Profiling tools produce
multiple raw artifacts for equivalent inference conditions. A local ingestion
pipeline normalizes and correlates those artifacts without erasing provenance.

## Logical Components

```text
Experiment Definition
        |
Inference Harness + Semantic Ranges
        |
        +--> PyTorch Profiler Pass
        +--> Nsight Systems Pass
        +--> Nsight Compute Pass
        |
Immutable Raw Artifact Bundle
        |
Versioned Parsers -> Normalized Evidence Store
        |
Correlation + Derived Metrics + Candidate Rules
        |
Read-only Analysis API
        |
Browser Graphs and Tables
```

## Canonical Identity

- `experiment_id`: logical research experiment
- `condition_id`: hash of all fields required for valid comparison
- `run_id`: one process execution
- `pass_id`: profiler mode within a condition
- `entity_id`: normalized range/operator/kernel/allocation identity

Cross-pass links are valid only under the same `condition_id`.

## Evidence Model

Every value and relationship carries:

- `evidence_type`: `observed`, `derived`, or `inferred`
- `link_type`: `exact_within_run` or `correlated_across_runs`
- `source_artifact`
- `source_location`
- `method`
- `confidence`
- `limitations`

## Profiling Passes

### PyTorch Pass

Collect semantic ranges, CPU/CUDA operator events, shapes where useful, and
memory timelines. Because eager-mode module hierarchy may not be automatically
available, explicit layer/submodule ranges are required.

### Nsight Systems Pass

Collect CUDA API and GPU timeline activity. NVTX ranges project semantic CPU
ranges onto GPU activity. Export structured data for ingestion.

### Nsight Compute Pass

Target selected kernels or ranges for memory workload analysis, cache hit
rates, memory requests, achieved bandwidth, and roofline-related metrics when
supported.

## Storage Boundary

Raw artifacts are immutable and not served as the primary query model. The
normalized store is versioned and rebuildable from raw artifacts. The initial
implementation should use a local embedded analytical store selected during
the WSL2 spike; remote infrastructure is outside V1.

## Browser Views

- Experiment and capability overview
- Request/prefill/decode/token timeline
- Layer/operator/kernel hierarchy
- Memory allocation timeline
- Cache and bandwidth metric tables and charts
- Ranked candidate evidence view

## Known Architectural Risks

- Hardware counters may be unavailable or require permissions.
- WSL2 tool behavior may vary by Windows driver and OS build.
- Kernel replay changes runtime characteristics.
- Kernel names and counts may vary between runs.
- Profiling output schemas may change between tool versions.

These risks are handled through capability reports, versioned adapters, strict
condition identity, explicit confidence, and fixture-based parser tests.
