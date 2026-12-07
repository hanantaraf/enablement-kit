#!/usr/bin/env bash
# Lesson 01 lab — start a vLLM OpenAI-compatible server.
# Defaults match the companion project; override with env vars for your hardware.
#
#   MODEL=Qwen/Qwen3-8B  — swap to Qwen/Qwen3-0.6B on a local 24GB card
#   PORT=8000            — the bench client defaults to http://localhost:8000
#
# Usage:  bash serve_vllm.sh        (leave running; open a second shell for the client)
set -euo pipefail

MODEL="${MODEL:-Qwen/Qwen3-8B}"
PORT="${PORT:-8000}"

echo "Serving $MODEL on port $PORT"
echo "First request will be slow (warmup). Stop with Ctrl+C."

python3 -m vllm.entrypoints.openai.api_server \
  --model "$MODEL" \
  --port "$PORT" \
  --max-model-len 4096
