# 第 03 课 — 像 SRE 一样排查延迟

**目标：** 不再猜测模型"为什么慢"——学会读百分位数、隔离前缀缓存效应，
并判断投机解码何时有用、何时帮倒忙。

> English version: [README.md](README.md)

## 为什么有这门课

"慢"从来不是一件事。p95 飙升可能是排队、缓存未命中，或者算子掉出了快路径。
SRE 不会说"它慢"——他们会说*哪个*数字变了、*为什么*。学完本课，你也会。

## 学完你将掌握的概念

| 术语 | 通俗解释 |
|---|---|
| **p50 / p95** | 普通用户的体验 / 最差 5% 用户的体验 |
| **前缀缓存** | 复用共享长提示词的 KV 缓存 |
| **投机解码** | 小模型先起草 token，大模型只验证 |
| **排队 vs 计算** | 等 GPU 空位 vs 真正在算 |

## 实验（60 分钟，GPU 约 ¥10）

1. **前缀缓存实验。** 用 `lab/big_prompt.txt` 里的长共享提示词，跑两遍第 01 课
   的并发扫描：
   ```bash
   python3 ../01-serve-open-model-production/lab/bench_client.py \
     --shared-prefix "$(cat lab/big_prompt.txt)" --prefix-caching on  --out prefix_on.csv
   # 用 --no-enable-prefix-caching 重启服务器，然后：
   python3 ../01-serve-open-model-production/lab/bench_client.py \
     --shared-prefix "$(cat lab/big_prompt.txt)" --prefix-caching off --out prefix_off.csv
   ```
2. **对比两份 CSV 的 TTFT p50。** 参考数据中，并发=1 时开缓存 TTFT 为 0.024 s、
   关缓存为 0.065 s——差了将近 3 倍，而聚合吞吐几乎没变。
   延迟和吞吐是两个不同的旋钮。
3. **投机解码。** 用草稿模型重启服务器（`--speculative-model`），重跑扫描，
   找到投机解码"不再帮忙"的并发临界点。参考：单用户 84.7 → 88.9 tok/s
   （变快），但高并发下优势缩小甚至反转——找到你的交叉点。

## 练习

1. **读尾部：** 你的 TTFT p95 在哪个并发首次超过 300 ms？是排队还是算力不足？
   怎么判断？
2. **用自己的话讲机制：** 为什么前缀缓存能降 TTFT 却不影响逐 token 速度？
3. **SRE 实战：** 客户反馈"早上 9 点聊天机器人很卡"。你最先调哪两份 CSV 里的
   哪两列？为什么？

## 故障模式

- 只看均值不看 p95——均值掩盖了体验最差的用户。
- 只在并发=1 下测投机解码，然后上线服务 32 个用户。
- 忘记预热在这里也存在：第一个带缓存前缀的请求必然未命中。
