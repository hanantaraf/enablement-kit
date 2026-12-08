# Lesson 03 — Debug latency like an SRE

🎬 **Narrated walkthrough (2.5 min):** [video/lesson03_debug_latency_sre.mp4](video/lesson03_debug_latency_sre.mp4)

**Goal:** stop guessing why a model "feels slow" — read percentiles, isolate
prefix caching, and know when speculative decoding helps versus hurts.

> 中文版本：[README.zh.md](README.zh.md)

## Why this lesson exists

"Slow" is never one thing. A p95 spike can be a queue, a cache miss, or a kernel
falling off a fast path. SREs don't say "it's slow" — they say *which* number moved
and *why*. After this lesson, so do you.

## Concepts you will own

| Term | Plain meaning |
|---|---|
| **p50 / p95** | The middle experience / the bad-tail experience |
| **Prefix caching** | Reusing the KV cache of a shared prompt prefix |
| **Speculative decoding** | A small draft model proposes tokens the big model verifies |
| **Queueing vs compute** | Waiting for a GPU slot vs actually computing |

## The lab (60 min, ~$1.50 of GPU)

1. **Prefix caching experiment.** Run the Lesson 01 sweep twice with the long
   shared prompt in `lab/big_prompt.txt`:
   ```bash
   python3 ../01-serve-open-model-production/lab/bench_client.py \
     --shared-prefix "$(cat lab/big_prompt.txt)" --prefix-caching on  --out prefix_on.csv
   # restart server with --no-enable-prefix-caching, then:
   python3 ../01-serve-open-model-production/lab/bench_client.py \
     --shared-prefix "$(cat lab/big_prompt.txt)" --prefix-caching off --out prefix_off.csv
   ```
2. **Compare TTFT p50 across the two CSVs.** In the reference data, concurrency=1
   TTFT was 0.024 s with cache on vs 0.065 s off — nearly 3x. Aggregate throughput
   barely moved. Latency and throughput are different dials.
3. **Speculative decoding.** Restart the server with a draft model
   (`--speculative-model`), re-run the sweep, and find the concurrency where
   spec-dec stops helping. Reference: single user 84.7 → 88.9 tok/s (faster),
   but at high concurrency the advantage shrinks or inverts — find your crossover.

## Exercises

1. **Read the tail:** at which concurrency does YOUR TTFT p95 first cross 300 ms?
   Is that queueing or compute? How do you know?
2. **Mechanism in your own words:** why does prefix caching cut TTFT but not
   per-token speed?
3. **SRE call:** a client reports "the chatbot feels laggy at 9am." Which two
   columns from which CSVs do you pull first, and why?

## Failure modes

- Trusting the mean instead of p95 — the mean hides your worst users.
- Benchmarking spec-dec at concurrency 1 only and shipping it for 32 users.
- Forgetting that warmup exists here too: the first cached-prefix request is a miss.
