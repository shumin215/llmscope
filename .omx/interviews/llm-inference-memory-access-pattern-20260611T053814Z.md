# Deep Interview Summary: LLMScope

## Metadata

- Profile: Standard
- Context: Greenfield
- Rounds: 8
- Final ambiguity: 9%
- Threshold: 20%
- Context snapshot: `.omx/context/llm-inference-memory-access-pattern-20260601T095400Z.md`

## Clarified Intent

Build a web-based integrated analysis environment that helps a human analyst
understand memory access behavior during local LLM inference and identify likely
cache or memory-bandwidth bottlenecks.

The product name selected after the interview is **LLMScope**.

## Interview Decisions

1. Analyze the full observable path from an LLM request through model layers,
   PyTorch operators, CUDA kernels, and GPU memory/cache/bandwidth statistics.
2. Use PyTorch and Hugging Face Transformers as the V1 inference stack.
3. Run experiments in Linux under WSL2 using the local NVIDIA GPU.
4. Limit V1 to locally executable small models and local profiling.
5. Present linked data as graphs and tables that support human analysis.
6. Permit multiple profiling runs under equivalent inference conditions.
7. Mark cross-run joins as correlated evidence, not exact causal linkage.
8. Allow autonomous selection of the model, profiling tools, data schema,
   storage, web stack, visualization libraries, metrics, and bottleneck rules,
   subject to research and compatibility validation.

## Local Hardware Evidence

- NVIDIA GeForce GTX 1660 SUPER
- 6144 MiB VRAM
- CUDA compute capability 7.5
- 12 logical processors
- Detailed CPU and system queries were denied in the current environment

## Explicit Non-goals

- Training and fine-tuning analysis
- Model accuracy or output-quality evaluation
- Automatic bottleneck optimization
- llama.cpp support
- Server-class, distributed, remote, or multi-GPU execution
- Models that cannot execute on the local GPU
- Native Windows experiment support

## Pressure Pass Finding

The initial request covered every software-to-hardware layer despite limited
local hardware. The scope was resolved by retaining the full observable layer
path while restricting V1 data collection to local inference. Server-class
traces and imports are deferred.

## Condensed Transcript

- Round 1: The output should support cache and memory-bandwidth bottleneck
  analysis through an integrated web visualization.
- Round 2: The user wants the full high-level software to hardware path.
- Round 3: V1 will use local profiling only.
- Round 4: V1 will use PyTorch and Hugging Face Transformers.
- Round 5: Non-goals were confirmed; experiments will run under WSL Linux.
- Round 6: Graphs and tables must make human bottleneck analysis practical.
- Round 7: Multiple equivalent profiling runs may be correlated.
- Round 8: Implementation technology choices may be made autonomously after
  research and validation.
