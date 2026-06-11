# Consensus Implementation Plan

## Outcome

Prepare and implement **LLMScope**, a WSL2-local profiling and visualization platform that
correlates PyTorch/Hugging Face inference activity with GPU memory-system
evidence while preserving uncertainty and provenance.

## RALPLAN-DR Summary

### Principles

1. Preserve raw evidence before interpretation.
2. Separate observed, derived, and inferred data.
3. Prefer reproducibility over a single overloaded profiling run.
4. Degrade explicitly when hardware or WSL2 cannot expose a metric.
5. Build for human analysis, not automatic optimization.

### Decision Drivers

1. GTX 1660 SUPER and WSL2 profiling capability
2. Cross-layer correlation quality and honesty
3. Low-resource, reproducible local operation

### Viable Options

#### Option A: Multi-pass profiling with normalized correlation

- Pros: supports broad visibility; keeps each profiler focused; permits
  hardware-counter replay; aligns with the agreed correlation boundary.
- Cons: cannot claim exact causality across passes; needs strict condition
  identity and confidence modeling.

#### Option B: PyTorch-profiler-only first version

- Pros: simplest setup and strongest high-level context.
- Cons: insufficient cache and detailed memory-bandwidth evidence; misses the
  primary product goal.

#### Option C: Nsight-first standalone workflow

- Pros: strongest GPU timeline and hardware-counter analysis.
- Cons: weak model-layer semantics and less integrated user journey.

### Decision

Choose Option A. Use explicit application ranges and stable experiment
conditions to maximize correlation quality. Retain Option B as a degraded
capability mode when Nsight profiling is unavailable.

## Architecture Decision Record

### Decision

Use a multi-pass collector with:

- PyTorch Profiler for operator timing and memory activity
- Explicit PyTorch record functions and NVTX ranges for semantic boundaries
- Nsight Systems CLI for CUDA API and kernel timelines
- Nsight Compute CLI for selected per-kernel memory/cache/bandwidth metrics
- Immutable raw artifacts plus a normalized local analytical store
- A Python API and browser frontend for linked analysis views

The exact package versions and frontend libraries are selected during the WSL2
bootstrap spike, then pinned.

### Drivers

- WSL2 and Turing-class profiler support
- Need to link high-level semantic ranges to lower-level kernels
- Nsight Compute may replay kernels or ranges to collect counters
- Requirement to expose provenance and uncertainty

### Alternatives Considered

- Single profiling run: rejected because combined tracing and counter
  collection can introduce incompatible overhead and collection behavior.
- Browser parsing raw profiler formats directly: rejected because schemas are
  tool-specific and correlation requires a normalized evidence model.
- Remote database/service: rejected because V1 is local-first.

### Consequences

- Correlation logic becomes a first-class subsystem.
- Experiment identity and reproducibility checks are mandatory.
- Raw artifact storage can grow; retention controls are required later.
- Capability detection must precede profiling.

### Follow-ups

- Validate WSL2 distro and profiler access before implementation.
- Pin versions only after a successful capability spike.
- Revisit trace import and server-class experiments after V1.

## Work Breakdown

### Phase 0: WSL2 Capability Gate

1. Install or select a WSL2 Linux distro.
2. Verify current Windows NVIDIA driver exposes CUDA inside WSL2.
3. Install a compatible Python environment, PyTorch build, Transformers, and
   NVIDIA CLI profiling tools.
4. Run a capability script that records versions, permissions, supported
   profiler activities, and available metrics.
5. Smoke-test `Qwen/Qwen2.5-0.5B-Instruct`; fall back to a smaller deterministic
   fixture model only if the reference model cannot profile reliably.

Exit: capability report identifies supported and unavailable collection paths.

### Phase 1: Experiment Contract and Instrumentation

1. Define versioned experiment configuration and identity rules.
2. Build a deterministic inference harness with warm-up, prefill, and decode
   phases.
3. Add explicit semantic ranges for request, phases, token steps, layers, and
   selected submodules.
4. Capture baseline latency separately from profiled latency.

Exit: repeatable runs emit metadata and semantic ranges.

### Phase 2: Profiling Passes

1. Implement PyTorch operator and memory pass.
2. Implement Nsight Systems timeline pass and structured export.
3. Implement Nsight Compute targeted kernel/range pass.
4. Preserve commands, logs, raw outputs, and capability failures.

Exit: each supported pass produces immutable raw artifacts under one condition.

### Phase 3: Evidence Model and Ingestion

1. Define normalized schema for experiments, runs, ranges, operators, kernels,
   allocations, metrics, links, and candidates.
2. Parse each raw format behind version-aware adapters.
3. Link exact within-run relationships.
4. Correlate cross-run relationships using semantic range, normalized kernel
   name, order, shape/context, and condition identity.
5. Assign method, confidence, and rationale.

Exit: fixture and reference artifacts produce queryable, provenance-preserving
data.

### Phase 4: Analysis API and Bottleneck Heuristics

1. Expose experiment summaries and hierarchy queries.
2. Compute phase/entity contributions and available memory-system metrics.
3. Implement transparent candidate rules for bandwidth saturation, cache miss
   pressure, memory-bound kernels, allocation pressure, and long-latency
   contributors.
4. Return evidence and limitations with every candidate.

Exit: API answers the V1 human-analysis questions from fixture data.

### Phase 5: Browser Visualization

1. Build dense experiment overview and capability summary.
2. Build linked hierarchical timeline and sortable tables.
3. Build memory/cache/bandwidth metric views.
4. Build candidate evidence panel with provenance and confidence.
5. Add filters by phase, token, layer, operator, kernel, and evidence type.

Exit: analyst can complete the defined user journey.

### Phase 6: Validation and Documentation

1. Run unit and GPU-free fixture tests.
2. Run WSL2/GPU capability and reference experiment tests.
3. Validate correlation labels and unsupported metric behavior.
4. Manually verify browser views.
5. Document setup, commands, expected outputs, and known limitations.

Exit: PRD acceptance criteria and test specification are satisfied.

## Architect Review

### Strongest Antithesis

Detailed hardware-counter integration may dominate the project while the local
Turing GPU and WSL2 expose an incomplete or permission-sensitive metric set.
A useful V1 could instead focus on high-quality semantic ranges, operator
timelines, and allocation behavior.

### Synthesis

Keep cache/bandwidth counters in the core goal but make capability detection and
degraded operation architectural requirements. This prevents unsupported
counters from blocking the integrated environment while preserving the primary
research question.

### Tradeoff Tension

More profiling detail increases collection overhead and reduces comparability.
The plan resolves this by separating passes and reporting baseline versus
profiled behavior.

## Critic Review

Verdict: APPROVE

The selected option follows the stated principles, explicitly rejects false
causal claims, contains testable phase exits, and includes recovery paths for
WSL2/tool limitations. Implementation must not skip Phase 0 or silently replace
unavailable metrics with inferred values.

## Available Agent Types for Future Execution

- `researcher`: confirm current official compatibility and version constraints
- `architect`: maintain evidence and correlation boundaries
- `executor`: implement collector, ingestion, API, and frontend slices
- `test-engineer`: fixtures, capability tests, and end-to-end validation
- `verifier`: validate acceptance criteria and evidence claims

## Future Execution Guidance

- Sequential `$ralph`: best for Phase 0 through Phase 3 because toolchain
  validation and schema decisions are dependent.
- Coordinated `$team`: useful after the schema is stable, with separate lanes
  for ingestion/API, frontend, and test fixtures.
- Team verification path: test-engineer validates fixtures and GPU checks,
  verifier audits acceptance criteria, and architect reviews evidence claims.
