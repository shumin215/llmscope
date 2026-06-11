"""Run a small deterministic Hugging Face inference smoke test."""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
DEFAULT_PROMPT = "Explain in one sentence why profiling overhead must be reported."


def run_smoke(
    *,
    model_id: str,
    prompt: str,
    max_new_tokens: int,
    seed: int,
) -> dict[str, Any]:
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if not torch.cuda.is_available():
        raise RuntimeError("PyTorch CUDA access is required for the reference smoke test")

    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.cuda.reset_peak_memory_stats()

    load_started = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float16)
    model.to("cuda")
    model.eval()
    torch.cuda.synchronize()
    load_seconds = time.perf_counter() - load_started

    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    with torch.inference_mode():
        model.generate(**inputs, max_new_tokens=1, do_sample=False)
    torch.cuda.synchronize()

    torch.cuda.reset_peak_memory_stats()
    inference_started = time.perf_counter()
    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
        )
    torch.cuda.synchronize()
    inference_seconds = time.perf_counter() - inference_started
    generated_tokens = outputs.shape[-1] - inputs.input_ids.shape[-1]

    return {
        "schema_version": "1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "passed",
        "model": {
            "id": model_id,
            "revision": getattr(model.config, "_commit_hash", None),
            "dtype": str(model.dtype),
        },
        "input": {
            "prompt": prompt,
            "input_tokens": inputs.input_ids.shape[-1],
            "max_new_tokens": max_new_tokens,
            "seed": seed,
        },
        "result": {
            "generated_tokens": generated_tokens,
            "output_text": tokenizer.decode(outputs[0], skip_special_tokens=True),
            "load_seconds": load_seconds,
            "inference_seconds": inference_seconds,
            "peak_cuda_memory_bytes": torch.cuda.max_memory_allocated(),
        },
        "environment": {
            "python_version": platform.python_version(),
            "torch_version": torch.__version__,
            "transformers_version": transformers.__version__,
            "cuda_version": torch.version.cuda,
            "gpu_name": torch.cuda.get_device_name(0),
        },
    }


def _write_report(report: dict[str, Any], output: Path | None) -> None:
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if output is None:
        sys.stdout.write(rendered)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the LLMScope reference Hugging Face inference smoke test."
    )
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--max-new-tokens", type=int, default=8)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.max_new_tokens < 1:
        _build_parser().error("--max-new-tokens must be at least 1")

    try:
        report = run_smoke(
            model_id=args.model,
            prompt=args.prompt,
            max_new_tokens=args.max_new_tokens,
            seed=args.seed,
        )
    except Exception as exc:
        report = {
            "schema_version": "1",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "status": "failed",
            "model": {"id": args.model},
            "error": {
                "type": type(exc).__name__,
                "message": str(exc),
            },
        }
        _write_report(report, args.output)
        return 1

    _write_report(report, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
