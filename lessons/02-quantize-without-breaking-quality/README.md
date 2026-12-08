# Lesson 02 — Quantize without breaking quality

🎬 **Narrated walkthrough (3 min):** [video/lesson02_quantize_quality_gate.mp4](video/lesson02_quantize_quality_gate.mp4)

**Goal:** run INT4 quantization with an automated quality gate, so you can prove —
not hope — that the cheaper model is still correct.

> 中文版本：[README.zh.md](README.zh.md)

## Why this lesson exists

Quantization is the single highest-leverage trick in LLM serving: the same model,
**2.6x less memory, 2x single-user speed**. But every quantization story ends with
"...and quality was fine" — said without proof. In this lesson you build the proof
first, then the speed.

## Concepts you will own

| Term | Plain meaning |
|---|---|
| **FP16** | Full-precision weights — the quality baseline |
| **INT4 (AWQ/GPTQ)** | Weights compressed to 4-bit; two popular recipes |
| **Quality gate** | An automated test run *before every model swap* |
| **Pseudo-perplexity (PPL)** | A fixed-text fluency score — comparable across configs |
| **Memory/speed/quality triangle** | You never get all three; you choose two and prove the third |

## The lab (60–90 min, ~$1.50 of GPU)

1. **Gate the baseline.** Start the FP16 server (Lesson 01), then:
   `python3 lab/quality_gate.py --model Qwen/Qwen3-8B --tag fp16`
2. **Swap to INT4.** Restart the server with the AWQ checkpoint:
   `MODEL=Qwen/Qwen3-8B-AWQ bash ../01-serve-open-model-production/lab/serve_vllm.sh`
3. **Gate again, immediately — before any benchmark:**
   `python3 lab/quality_gate.py --model Qwen/Qwen3-8B-AWQ --tag awq`
4. **Only now benchmark.** Re-run the Lesson 01 sweep with `--quant awq`.
5. Compare your four numbers (weights, quiz, PPL, tok/s) to the reference table
   in this folder's [data section](#reference-results).

### Reference results (from the companion project, A100)

| Config | Weights | Quiz (20q) | PPL ↓ | tok/s 1 user | tok/s 32 users |
|---|---:|---:|---:|---:|---:|
| 8B FP16 | 15.44 GB | 20/20 | **1.899** | 86 | 2,447 |
| 8B AWQ | 5.91 GB | 20/20 | 2.388 | **173** | 3,948 |
| 8B GPTQ-Int4 | 5.91 GB | 20/20 | 2.550 | 172 | 3,966 |
| **14B AWQ** | 9.64 GB | 20/20 | **1.911** | 122 | 2,558 |

**Key finding:** the quantized 14B matches FP16 8B quality (PPL 1.911 vs 1.899) at
38% less memory. You would never guess that — you only find it by measuring.

## Exercises

1. **Gate discipline:** what would you do if the AWQ quiz came back 17/20?
   (Hint: the answer is not "ship it anyway".)
2. **Decision memo:** one A100, must serve 32 users with TTFT p50 < 150 ms.
   FP16 8B, AWQ 8B, or AWQ 14B? Defend with your CSVs.
3. **Stretch:** gate GPTQ-Int4 the same way. Which recipe do you trust more,
   and which number made you decide?

## Failure modes

- PPL slightly worse on INT4 is normal (2.388 vs 1.899) — the quiz is the sharper test.
- "It passed yesterday" doesn't count — the gate runs before **every** swap.
- If the server OOMs on FP16 but not on AWQ, you just learned why quantization
  exists. Write it down.
