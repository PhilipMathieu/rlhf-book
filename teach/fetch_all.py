#!/usr/bin/env python3
import json, subprocess, time
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi

CHANNEL_ID = "UCayQjCHzSnqPszcHNMmfkSg"
SUBS_DIR = Path("subs")

def get_channel_video_ids():
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--print", "%(id)s",
         f"https://www.youtube.com/channel/{CHANNEL_ID}/videos"],
        capture_output=True, text=True, timeout=60)
    return [l.strip() for l in r.stdout.splitlines() if l.strip()]

def get_title(vid):
    r = subprocess.run(["curl", "-s",
        f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"],
        capture_output=True, text=True, timeout=10)
    try: return json.loads(r.stdout).get("title", vid)
    except: return vid

def to_vtt(transcript):
    lines = ["WEBVTT", ""]
    for i, cue in enumerate(transcript, 1):
        def fmt(t):
            h, m = int(t // 3600), int((t % 3600) // 60)
            s, ms = int(t % 60), int((t % 1) * 1000)
            return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"
        lines += [str(i), f"{fmt(cue.start)} --> {fmt(cue.start + cue.duration)}", cue.text, ""]
    return "\n".join(lines)

SUBS_DIR.mkdir(exist_ok=True)
ytt = YouTubeTranscriptApi()
all_ids = get_channel_video_ids()
existing = {p.name.split(".")[0] for p in SUBS_DIR.glob("*.en.vtt")}
remaining = [v for v in all_ids if v not in existing]
print(f"Have {len(existing)}, need {len(remaining)}")

for i, vid in enumerate(remaining, 1):
    print(f"[{i}/{len(remaining)}] {vid}...", end=" ", flush=True)
    try:
        t = ytt.fetch(vid)
        (SUBS_DIR / f"{vid}.en.vtt").write_text(to_vtt(t), encoding="utf-8")
        title = get_title(vid)
        (SUBS_DIR / f"{vid}.info.json").write_text(json.dumps({"id": vid, "title": title}))
        print(f"OK ({len(t)} cues) - {title[:60]}")
        time.sleep(2)
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")
        time.sleep(5)

print("Done!")

