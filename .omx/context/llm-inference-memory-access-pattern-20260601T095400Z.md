# Deep Interview Context Snapshot

## Task Statement
Start a new project focused on analyzing the memory access patterns required when modern LLM models perform inference.

## Desired Outcome
Unknown. The user wants to explain the project through an interview before execution.

## Stated Solution
Conduct an interview to clarify the exact topic, scope, and work products for the project.

## Probable Intent Hypothesis
The user likely wants a rigorous research or engineering artifact that characterizes how LLM inference stresses memory systems, possibly to inform optimization, hardware evaluation, benchmarking, or model/runtime design.

## Known Facts / Evidence
- Workspace currently appears to be greenfield.
- `rg --files` found no implementation files.
- Top-level directory contains `.omx` only.
- `omx explore` was attempted but blocked by PowerShell script execution policy.

## Constraints
- Deep-interview mode: no implementation until requirements are clarified.
- Current surface is outside tmux, so `omx question` is unavailable; use one concise plain-text question per round.

## Unknowns / Open Questions
- Intended audience and final artifact type.
- Whether this is a paper-style research survey, benchmark suite, simulator, code prototype, dataset, visualization, or implementation guidance.
- Target model families, inference modes, and hardware/runtime stack.
- Required depth: conceptual, empirical, code-level, or hardware-counter-level.
- Success criteria and validation method.

## Decision-Boundary Unknowns
- Which technical choices the agent may decide independently.
- Which topics must be confirmed before inclusion or exclusion.
- Whether external web research is expected or restricted.

## Likely Codebase Touchpoints
None yet. New project structure may be created after interview and planning.

## Prompt-Safe Initial-Context Summary Status
not_needed
