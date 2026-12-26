# The Enablement Kit

**Learn to serve, quantize, and debug open LLMs in production — hands-on, reproducible, bilingual (EN/中文).**

Built by [Hanan Taraf](https://github.com/hanantaraf) from the
[Qwen3 inference-optimization project](https://github.com/hanantaraf/qwen3-inference-optimization).
Every lesson uses the same harness and CSVs that project produced, so every number you
see is one you can regenerate yourself.

> 中文简介：本套件教你像生产团队一样部署、量化和调试开源大模型。每节课都有可运行的
> 实验脚本和中英双语文本，所有数字都可用一条命令复现。

**Applied AI-enablement case study:** [English](case-studies/ai-enablement-clinic-en.md) · [中文](case-studies/ai-enablement-clinic-zh.md)

---

## Who this is for

- Developers who can call an API but have never served a model themselves
- Technical operators / solutions engineers who need to evaluate LLM infrastructure claims
- Anyone preparing for AI-enablement, DevRel, or ML-infrastructure roles

No prior GPU experience needed. Each lesson runs on a rented ~$1/hr GPU (or a local
24 GB card for smaller models).

## The lessons

| # | Lesson | What you'll be able to do | Status |
|---|---|---|---|
| 01 | [Serve an open model in production](lessons/01-serve-open-model-production/) | Start a vLLM server, measure TTFT/throughput under concurrency, read the trade-off | ✅ Ready |
| 02 | [Quantize without breaking quality](lessons/02-quantize-without-breaking-quality/) | Run AWQ/GPTQ INT4 with an automated quality gate before every swap | ✅ Ready |
| 03 | [Debug latency like an SRE](lessons/03-debug-latency-like-an-sre/) | Read p50/p95 TTFT, spot prefix-caching and speculative-decoding effects | ✅ Ready |

Each lesson = runnable lab + EN/ZH text. **Videos (narrated walkthroughs) are in
production** — they land here as they're published.

## The Atomizer (soon)

`atomizer/` — the pipeline that turns each lesson into platform-native multilingual
shorts (YouTube Shorts, Bilibili, LinkedIn) with a CSV metrics dashboard. This is the
same automation that runs the author's daily content brand.

## Partner Track (for non-engineers)

`partner-track/` — enablement material for business teams: prompt engineering + API
integration without a CS background. Built on the same "quality gates, not vibes"
philosophy.

## Philosophy

1. **One variable at a time.** Every benchmark changes exactly one thing.
2. **Quality gates before swaps.** Never trade quality silently for speed or memory.
3. **Every claim is a CSV.** If you can't reproduce it, it isn't true.
