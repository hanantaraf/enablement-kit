# Lesson 01 — Serve an open model in production

🎬 **Narrated walkthrough (3 min):** [video/lesson01_serve_open_model.mp4](video/lesson01_serve_open_model.mp4)

**Goal:** by the end of this lesson you can start a production-grade LLM server,
hit it with concurrent traffic, and read the throughput/latency trade-off the way
an engineer at a model company would.

> 中文版本：[README.zh.md](README.zh.md)

## What you're learning and why it matters

"Calling GPT" and "serving a model" are different jobs. When a company self-hosts
an open model (Qwen, Llama, DeepSeek…), the first production question is always:

> How many users can one GPU handle before it feels slow?

That answer is not a vibe — it's a measured curve. In this lesson you produce that
curve yourself on a real GPU with the exact methodology used in the companion
[Qwen3 optimization project](https://github.com/hanantaraf/qwen3-inference-optimization).

## Concepts you will own by the end

| Term | Plain meaning | Where you'll see it |
|---|---|---|
| **vLLM** | The most popular open-source LLM serving engine | Your server process |
| **TTFT** (time to first token) | How long a user stares at a blank screen | Column in your CSV |
| **Continuous batching** | How one GPU serves 32 users at once | The scaling you'll measure |
| **Throughput (tok/s)** | How fast the *server* produces text | Aggregate column |
| **Per-request tok/s** | How fast *one user* sees text | Column that degrades gracefully |
| **QPS** | Requests finished per second | Column in your CSV |

## The lab (45–60 min, ~$1 of GPU)

1. Rent an A100/H100 (or use a local 24 GB card with `Qwen/Qwen3-0.6B`).
2. Start the server: `bash lab/serve_vllm.sh` — leave it running.
3. In a second shell: `python3 lab/bench_client.py --levels 1,2,4,8,16,32`
4. Open the generated CSV. Find: at what concurrency does TTFT cross 100 ms?
   How much does per-request speed drop from 1→32 users?

### Expected output (from the real project, A100 80GB, Qwen3-8B FP16)

| Concurrency | Aggregate tok/s | TTFT p50 | Per-request tok/s |
|---:|---:|---:|---:|
| 1 | 86 | 0.021 s | 86 |
| 8 | 664 | 0.055 s | 83 |
| 32 | 2,412 | 0.113 s | 76 |

Your numbers will differ — what matters is the *shape*: aggregate throughput
climbs ~28x while per-user speed drops ~12%. That is continuous batching, measured.

## Exercises (write your answers in a notes file)

1. **Baseline:** reproduce the sweep and compare each row to the table above.
   Which row differs most? Why might that be?
2. **Stretch:** re-run with `--max-tokens 256`. What changes, what doesn't?
3. **Think like an SRE:** your manager says "we need to serve 50 users."
   Using only your CSV, argue whether one A100 is enough — and define "enough"
   as a TTFT target.

## Common failure modes you'll hit (on purpose)

- `CUDA out of memory` on the server → the model doesn't fit; try a smaller one or INT4 (Lesson 02).
- Slow first request, fast rest → that's **warmup**; the harness excludes it and you should too.
- Weirdly fast TTFT at high concurrency → check prefix caching (Lesson 03).

## Next

[Lesson 02 — Quantize without breaking quality](../02-quantize-without-breaking-quality/):
same server, 2.6x less memory, 2x single-user speed — and a quality gate so you
never sacrifice correctness silently.
