# The Atomizer

**Status:** ✅ v1 working — `atomize.py` generates vertical 1080×1920 shorts
(EN cloned voice / ZH Tingting voice) per lesson scene, plus a metrics CSV.
**中文:** 内容原子化流水线——把每节课拆成多语言、平台原生的短视频。

## What it will do

Turn each Enablement Kit lesson into platform-native shorts:

1. **Input:** one lesson (README + lab + narration script)
2. **Split:** hook → concept → demo → exercise → CTA (5 atomic clips per lesson)
3. **Localize:** EN / 中文 / FR / ES versions (voice + captions per platform)
4. **Publish:** YouTube Shorts, Bilibili, LinkedIn — scheduled, API-driven
5. **Measure:** every post lands in a CSV metrics dashboard (views, watch %,
   click-throughs to the repo) — same "every claim is a CSV" philosophy as the lessons

## Design principles

- One lesson = one source of truth; clips are generated, never hand-copied
- Platform-native: no watermarked cross-posts, per-platform titles and tags
- The dashboard answers "which lesson actually grows the repo?" — not vanity metrics

## Next steps

- [ ] Extract clip-segmentation from the Project 1 narration pipeline (`narration_scripts/`)
- [ ] Define the CSV schema for the metrics dashboard
- [ ] First clip batch: Lesson 01 EN + ZH shorts
