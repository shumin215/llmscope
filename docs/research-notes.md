# Research Notes

These findings inform the implementation plan for **LLMScope**.

Research checked on June 11, 2026. Version numbers are planning references and
must be revalidated when implementation begins in WSL2.

## Findings

### WSL2 and NVIDIA Profiling

NVIDIA documents CUDA support for WSL2 and lists Nsight Systems CLI, CUPTI
trace, and developer profilers as supported on Volta and later GPUs under the
documented Windows/driver requirements. GTX 1660 SUPER is a Turing-class GPU,
so the architecture meets that generation boundary. WSL2 still has limitations,
including incomplete `nvidia-smi`/NVML queries and restricted memory features.

Planning consequence: start implementation with a capability gate and never
assume every hardware metric is available.

### PyTorch Profiler

PyTorch profiler supports CPU/CUDA activity, unaggregated events, Chrome trace
export, memory timeline export, and scheduled collection. Automatic module
hierarchy reporting is limited for eager-mode models.

Planning consequence: instrument semantic model boundaries explicitly rather
than relying only on automatic hierarchy.

### Nsight Systems

Nsight Systems supports NVTX ranges that project CPU semantic ranges onto GPU
activity. Its CLI can export reports to structured formats including SQLite,
JSON Lines, Arrow, and Parquet directories.

Planning consequence: use NVTX as the semantic bridge and ingest a structured
CLI export rather than scraping GUI output.

### Nsight Compute

Nsight Compute provides memory workload analysis covering transfers, cache hit
rates, instructions, and memory requests, and can provide roofline
visualizations when enabled.

Planning consequence: collect selected kernel/range metrics in a separate pass
and preserve replay/overhead limitations.

### Reference Model

The Hugging Face model card for `Qwen/Qwen2.5-0.5B-Instruct` identifies it as a
0.49B-parameter causal language model with 24 layers and an Apache-2.0 license.
It is a reasonable provisional modern decoder workload for a 6 GiB GPU, but
actual fit and profiler stability must be verified in WSL2.

## Official Sources

- PyTorch profiler:
  https://docs.pytorch.org/docs/stable/profiler.html
- PyTorch CUDA memory usage:
  https://docs.pytorch.org/docs/stable/torch_cuda_memory.html
- NVIDIA CUDA on WSL:
  https://docs.nvidia.com/cuda/wsl-user-guide/index.html
- NVIDIA Nsight Systems user guide:
  https://docs.nvidia.com/nsight-systems/UserGuide/index.html
- NVIDIA Nsight Compute user guide:
  https://docs.nvidia.com/nsight-compute/NsightCompute/index.html
- NVIDIA Nsight Compute profiling guide:
  https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html
- Qwen2.5 0.5B model card:
  https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
