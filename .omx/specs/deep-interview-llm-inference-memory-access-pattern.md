# Execution-Ready Specification: LLM Inference Memory Access Pattern Analyzer

## Metadata

- Profile: Standard
- Context type: Greenfield
- Interview rounds: 8
- Final ambiguity: 9%
- Required threshold: 20%
- Context snapshot: `.omx/context/llm-inference-memory-access-pattern-20260601T095400Z.md`
- Interview summary: `.omx/interviews/llm-inference-memory-access-pattern-20260611T053814Z.md`

## Intent

Create an integrated, browser-accessible analysis environment that helps a
human analyst inspect memory access behavior during local LLM inference and
identify likely cache and memory-bandwidth bottlenecks.

## Desired Outcome

When a small Hugging Face LLM performs inference under WSL2 Linux, the system
collects and connects observable data across:

`request/token interval -> model layer -> PyTorch operator -> CUDA kernel -> GPU memory/cache/bandwidth statistics`

The web interface presents the data through linked graphs and tables so an
analyst can identify the largest bottleneck candidates and inspect the evidence
supporting each conclusion.

## In Scope

- Local inference experiments under WSL2 Linux
- NVIDIA GeForce GTX 1660 SUPER with 6 GiB VRAM
- PyTorch and Hugging Face Transformers inference
- Small models that fit and execute on the local system
- Request-level and token-interval analysis where observable
- Model-layer, PyTorch-operator, CUDA-kernel, and GPU-memory statistic views
- Cache and memory-bandwidth bottleneck analysis
- Interactive browser-based graphs and tables
- Multiple profiling passes under equivalent inference conditions
- Human-readable bottleneck candidate evidence

## Out of Scope / Non-goals

- Training or fine-tuning
- Model accuracy or generated-output quality evaluation
- Automatic performance optimization or code rewriting
- llama.cpp
- Server-class GPU support
- Distributed, remote, multi-node, or multi-GPU inference
- Importing server-class or public traces
- Models that cannot run on the local system
- Native Windows profiling support

## Decision Boundaries

The implementation owner may autonomously select and revise:

- The small Hugging Face model used for the reference experiment
- PyTorch Profiler and compatible NVIDIA profiling tools
- Profiling pass design and synchronization strategy
- Metrics and initial bottleneck-candidate rules
- Collection schema, storage format, and processing pipeline
- Backend, frontend, and graph/table visualization libraries
- Repository structure and testing approach

Selections must be justified by official documentation, WSL2 compatibility,
GTX 1660 SUPER support, low local resource requirements, and reproducibility.

Scope expansion into any explicit non-goal requires user confirmation.

## Constraints

- Target experiment environment: Linux under WSL2
- Local GPU: NVIDIA GeForce GTX 1660 SUPER, 6144 MiB VRAM, compute capability 7.5
- The system must remain useful on non-server hardware.
- Profiling overhead and tool limitations must be visible to the analyst.
- Cross-run joins must be labeled `correlated`; they must not be represented as
  exact causal relationships.
- Views must distinguish directly observed values, derived values, and inferred
  bottleneck candidates.

## Testable Acceptance Criteria

1. A documented command runs a supported small Hugging Face model inference
   experiment under WSL2 on the local GPU.
2. The experiment produces data representing every observable target layer:
   request or token interval, model layer, PyTorch operator, CUDA kernel, and
   GPU memory/cache/bandwidth statistics.
3. Unsupported or unavailable metrics are explicitly reported rather than
   silently omitted or fabricated.
4. Equivalent multi-pass profiling results can be combined, with cross-run
   relationships visibly labeled as correlated.
5. A browser-accessible UI displays linked graphs and tables for navigating
   from high-level inference activity to lower-level statistics.
6. The UI presents ranked bottleneck candidates with supporting observed or
   derived metrics and their evidence type.
7. A human analyst can use the UI to identify at least one likely cache or
   memory-bandwidth bottleneck candidate from a reference run.
8. Collection and visualization behavior is covered by targeted automated
   tests; setup and experiment reproduction are documented.

## Assumptions Exposed and Resolved

- Assumption: Full-layer analysis requires server hardware.
  Resolution: Retain the full observable hierarchy but limit V1 to local
  profiling and locally executable models.
- Assumption: All hierarchy and hardware-counter data can be captured in one
  run.
  Resolution: Multiple equivalent profiling runs are permitted; cross-run
  relationships are explicitly correlations.
- Assumption: A fixed implementation stack must be selected during interview.
  Resolution: Tool and web-stack choices are delegated to the implementation
  owner after compatibility research and validation.

## Pressure-Pass Finding

The broad full-stack requirement was revisited against the 6 GiB local GPU
constraint. The final scope preserves end-to-end analytical intent while
excluding server-class execution, large models, and imported traces from V1.

## Technical Context

The workspace is greenfield and currently contains no implementation. Hardware
inspection confirmed the local NVIDIA GPU and logical processor count. Detailed
system queries were blocked by permissions, so WSL2 environment validation must
be performed during planning or implementation.

## Recommended Next Step

Run consensus planning against this specification. The plan should research and
validate the profiling toolchain before committing to architecture, then define
the data model, collection passes, visualization views, and verification plan.
