#!/usr/bin/env python3
"""
The Atomizer — turn Enablement Kit lesson scenes into platform-native shorts.

One lesson = one source of truth (the scene MP4s + narration scripts produced
by the lesson video pipeline). Clips are generated, never hand-copied.

Usage:
  python3 atomizer/atomize.py --lesson 01 --lang en
  python3 atomizer/atomize.py --lesson 01 --lang zh            # edge-tts natural voice
  python3 atomizer/atomize.py --lesson 01 --lang zh --voice say  # macOS Tingting fallback

EN clips reuse the per-scene MP4s (Hanan cloned voice) from the lesson build.
ZH clips re-narrate the same visuals with edge-tts (zh-CN-XiaoxiaoNeural) from
the lesson's video/narration_zh/*.txt translations.

Output: vertical 1080x1920 MP4s in atomizer/out/<lesson>/<lang>/, plus a
metrics CSV (atomizer/metrics.csv) row template per clip.

Note: no link bar is burned into the frames by default (platforms reject
on-screen off-platform links as marketing). Pass --link to add it back.
"""
import argparse, glob, os, subprocess
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # enablement-kit/
WORKSPACE = os.path.dirname(ROOT)                 # workspace root (build dirs live here)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

LESSONS = {
    "01": {
        "dir": "lessons/01-serve-open-model-production",
        "build": "video_build_l1",
        "scenes": ["hook", "server", "sweep", "curve", "failures", "close"],
        "titles_en": ["Why serving matters", "Boot a vLLM server",
                      "The concurrency sweep", "28x throughput, 12 percent cost",
                      "3 traps every beginner hits", "Run it yourself - $1"],
        "titles_zh": ["为什么模型服务重要", "启动 vLLM 服务器",
                      "并发压测实验", "吞吐提升28倍的代价",
                      "新手必踩的三个坑", "亲手跑一遍：1美元"],
    },
    "02": {
        "dir": "lessons/02-quantize-without-breaking-quality",
        "build": "video_build_l2",
        "scenes": ["hook", "why", "gate", "results", "finding", "close"],
        "titles_en": ["Quantize: proof before speed", "Why smaller = faster",
                      "The quality gate", "2x speed, measured",
                      "The 14B finding", "Decision memo exercise"],
        "titles_zh": ["量化：先证明，再提速", "为什么更小等于更快",
                      "质量门禁", "提速两倍，有实测", "14B 模型的发现", "决策备忘录练习"],
    },
    "03": {
        "dir": "lessons/03-debug-latency-like-an-sre",
        "build": "video_build_l3",
        "scenes": ["hook", "percentiles", "prefix", "specdec", "close"],
        "titles_en": ["Slow is never one thing", "p50 vs p95",
                      "Prefix caching, measured", "Spec-dec: helps vs hurts",
                      "The 9am incident exercise"],
        "titles_zh": ["慢，从来不是一件事", "p50 与 p95",
                      "前缀缓存实测", "投机解码的双刃剑", "早九点的故障练习"],
    },
    "p3": {
        "dir": os.path.join(WORKSPACE, "project3-finetune"),
        "build": "video_build_p3",
        "scenes": ["hook", "dataset", "train", "gate", "example", "close"],
        "titles_en": ["Fine-tune it", "The dataset is the moat",
                      "90 steps, $0.66", "The quality gate",
                      "Before vs after", "Full repo, all public"],
        "titles_zh": ["训练它", "数据集才是护城河",
                      "九十步,六十六美分", "质量门禁实测",
                      "前后对比", "全部公开"],
    },
}

FONT_LATIN = "/System/Library/Fonts/Menlo.ttc"
FONT_CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"
BG = "0x12141c"  # matches scene background (18,20,28)


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def dur(path):
    out = subprocess.run([FFMPEG, "-i", path, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    for line in out.splitlines():
        if "Duration" in line:
            t = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = t.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 5.0


def say_zh(text_path, out_audio, voice="edge"):
    if voice == "edge":
        tts = os.path.join(WORKSPACE, ".venv-tts", "bin", "edge-tts")
        run([tts, "--voice", "zh-CN-XiaoxiaoNeural", "--rate", "+8%",
             "-f", text_path, "--write-media", out_audio])
    else:
        run(["say", "-v", "Tingting", "-r", "190", "-o", out_audio,
             "-f", text_path])


def verticalize(src_mp4, audio, title, out_mp4, cjk=False, link=False):
    """Scale scene to 1080 wide, pad to 1080x1920, title above.
    Holds the last frame (tpad clone) if the new audio is longer."""
    font = FONT_CJK if cjk else FONT_LATIN
    t = (title.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
              .replace(",", "\\,"))
    vf = (f"scale=1080:-2,"
          f"pad=1080:1920:0:(oh-ih)/2+60:color={BG},"
          f"tpad=stop_mode=clone:stop_duration=90,"
          f"drawtext=fontfile='{font}':text='{t}':fontcolor=0x89b4fa:"
          f"fontsize=44:x=(w-text_w)/2:y=140")
    if link:
        vf += (f",drawtext=fontfile='{FONT_LATIN}':text='github.com/hanantaraf/enablement-kit':"
               f"fontcolor=0x7f849c:fontsize=30:x=(w-text_w)/2:y=h-130")
    run([FFMPEG, "-y", "-i", src_mp4, "-i", audio,
         "-filter_complex", f"[0:v]{vf}[v]",
         "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-shortest", out_mp4])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lesson", required=True, choices=sorted(LESSONS))
    ap.add_argument("--lang", required=True, choices=["en", "zh"])
    ap.add_argument("--voice", default="edge", choices=["edge", "say"],
                    help="ZH narration voice (default: edge-tts Xiaoxiao)")
    ap.add_argument("--link", action="store_true",
                    help="burn the repo link bar into the bottom of the frame")
    args = ap.parse_args()

    L = LESSONS[args.lesson]
    build_dir = os.path.join(WORKSPACE, L["build"])
    narr_zh = os.path.join(ROOT, L["dir"], "video/narration_zh")
    out_dir = os.path.join(HERE, "out", f"L{args.lesson}", args.lang)
    os.makedirs(out_dir, exist_ok=True)

    titles = L["titles_en"] if args.lang == "en" else L["titles_zh"]
    made = []
    for i, scene in enumerate(L["scenes"]):
        src = os.path.join(build_dir, f"scene{i}.mp4")
        assert os.path.exists(src), f"missing {src} — build the lesson video first"
        if args.lang == "en":
            audio = src  # scene MP4 already carries the cloned-voice track
        else:
            txt = sorted(glob.glob(os.path.join(narr_zh, "*.txt")))[i]
            ext = "mp3" if args.voice == "edge" else "aiff"
            audio = os.path.join(out_dir, f"zh_{i}.{ext}")
            say_zh(txt, audio, voice=args.voice)
        out = os.path.join(out_dir, f"L{args.lesson}_{args.lang}_{i+1}_{scene}.mp4")
        verticalize(src, audio, titles[i], out, cjk=(args.lang == "zh"),
                    link=args.link)
        made.append(out)
        print(f"clip {i+1}/{len(L['scenes'])}: {os.path.basename(out)} ({dur(out):.1f}s)", flush=True)

    # metrics CSV: one template row per clip, ready to fill per platform post
    csv_path = os.path.join(HERE, "metrics.csv")
    new = not os.path.exists(csv_path)
    with open(csv_path, "a") as f:
        if new:
            f.write("date,platform,lesson,clip,lang,url,views,watch_pct,repo_clicks\n")
        for o in made:
            name = os.path.splitext(os.path.basename(o))[0]
            f.write(f",,L{args.lesson},{name},{args.lang},,,,\n")
    print(f"\n{len(made)} clips -> {out_dir}")
    print(f"metrics rows appended -> {csv_path}")


if __name__ == "__main__":
    main()
