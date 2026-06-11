# Test Specification: LLM Inference Memory Access Pattern Analyzer

## Test Strategy

Separate deterministic, GPU-free contract tests from WSL2/GPU integration
tests. Treat profiler availability and metric support as capabilities, not
assumptions.

## Test Layers

### Unit Tests

- Stable identifiers are reproducible from normalized experiment conditions.
- Condition comparison rejects mismatched model revision, prompt, token count,
  dtype, seed, or software/hardware identity.
- Parsers normalize representative PyTorch, Nsight Systems, and Nsight Compute
  fixture artifacts.
- Evidence links enforce valid types:
  `exact_within_run`, `correlated_across_runs`, and `inferred`.
- Derived metrics preserve source references and units.
- Bottleneck heuristics return rationale, evidence type, and confidence.
- Missing metrics produce `unavailable` records rather than zero values.

### Integration Tests Without GPU

- Ingest a committed, minimal fixture bundle into a temporary analytical store.
- Query experiment hierarchy and linked entities through the API.
- Verify raw artifacts remain unchanged after ingestion.
- Verify API filters, pagination, sorting, and provenance responses.
- Render UI views from fixture data and verify linked selection behavior.

### WSL2/GPU Capability Tests

- Confirm WSL2 distro, kernel, Windows NVIDIA driver bridge, and CUDA visibility.
- Confirm `torch.cuda.is_available()` and record device capability.
- Confirm reference model fits and completes warm-up plus measured inference.
- Confirm PyTorch profiler emits CPU/CUDA events and memory artifacts.
- Confirm NVTX ranges appear in Nsight Systems output.
- Confirm Nsight Systems export produces a supported structured format.
- Confirm Nsight Compute can collect the selected memory workload metrics.
- Record unsupported metrics and permissions as explicit capability failures.

### End-to-End Acceptance Test

1. Execute the fixed reference experiment with at least three measured
   repetitions per profiling pass.
2. Ingest all raw outputs under one `condition_id`.
3. Verify within-run exact links and cross-run correlated links are distinct.
4. Open the browser UI and select a request/token phase.
5. Drill down to layer, operator, and kernel views.
6. Inspect at least one candidate with memory/cache/bandwidth evidence.
7. Verify the UI exposes provenance, confidence, and unsupported metrics.

## Reproducibility Checks

- Compare repeated unprofiled baseline latency and reject unstable experiment
  conditions above a documented variance threshold.
- Preserve warm-up policy and fixed generation parameters.
- Record all tool versions and command lines.
- Do not compare metrics across runs with different condition identity.

## Performance and Resource Checks

- Collector must avoid loading multiple model instances concurrently.
- Ingestion must process fixture and reference outputs within local memory
  limits.
- UI must remain usable with the reference experiment dataset.
- Profiling overhead must be reported separately from baseline latency.

## Failure Scenarios

- WSL2 distro absent
- CUDA unavailable in WSL2
- Reference model exceeds memory
- Nsight tool absent or metric unsupported
- Permission prevents hardware counter collection
- Profiler output schema changes
- Cross-run condition mismatch
- Partial or corrupted raw artifact

Every failure must produce an actionable capability or ingestion report.

## Verification Gate

Implementation cannot be called complete until:

- Unit and GPU-free integration tests pass.
- WSL2 capability report is captured.
- Reference end-to-end experiment passes or unsupported hardware metrics are
  explicitly documented.
- Browser views are manually verified against the reference dataset.
