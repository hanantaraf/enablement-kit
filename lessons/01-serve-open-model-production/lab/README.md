# Lab — how to run

## Requirements

- Python 3.10+ with `pip install httpx`
- A GPU reachable by the server step (rented A100/H100, or local NVIDIA card)
- `pip install vllm` on the machine that runs the server (Linux + CUDA)

## Steps

1. **Terminal 1 — the server:**

   ```bash
   bash serve_vllm.sh
   ```

   Leave it running. On a local 24 GB card use a small model instead:

   ```bash
   MODEL=Qwen/Qwen3-0.6B bash serve_vllm.sh
   ```

2. **Terminal 2 — the client:**

   ```bash
   python3 bench_client.py --levels 1,2,4,8,16,32
   # small local model:
   python3 bench_client.py --model Qwen/Qwen3-0.6B --levels 1,2,4,8
   ```

3. **Read the CSV** it saved (`bench_*.csv`) and answer the exercises in the lesson README.

## What good output looks like

```
config: {"engine": "vllm", "engine_version": "...", "gpu": "NVIDIA A100 ...", ...}
warmup...
concurrency=1 requests=16 ...
   {"concurrency": 1, ..., "ttft_p50_s": 0.021, "agg_out_toks_per_s": 86}
concurrency=2 requests=16 ...
...
saved: bench_vllm_Qwen_Qwen3-8B_fp16_20261207_120000.csv
```

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Server dies with OOM | Model too big for VRAM | Smaller model, or Lesson 02 (INT4) |
| Client errors `connection refused` | Server not up yet / wrong port | Wait for "Uvicorn running", check `--url` |
| First level slow, rest fast | Normal — warmup excluded by design | Nothing |
| High error count at level 32 | Server queue saturated | That's a finding! Note it in exercises |
