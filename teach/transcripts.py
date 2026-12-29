#!/usr/bin/env python3
"""Searchable transcripts for Nathan Lambert's Post-Training Course (YouTube).

Usage:
    python transcripts.py download          # fetch English captions via yt-dlp (no video download)
    python transcripts.py index             # parse captions into index.json
    python transcripts.py list              # list indexed videos
    python transcripts.py search "query"    # full-text search with timestamps

Requires: yt-dlp (https://github.com/yt-dlp/yt-dlp). Standard library only otherwise.
Run all commands from the folder where you want subs/ and index.json created.

Note: YouTube rate-limits datacenter IPs, so 'download' usually needs to run
on a residential/local connection. 'index', 'list', and 'search' are offline.
"""

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLL1tdVxB1CpVpEtMHxwuR4uI4Lxjw00_y"
SUBS_DIR = Path("subs")
INDEX_FILE = Path("index.json")

TIME_RE = re.compile(
    r"^(?:(\d{2}):)?(\d{2}):(\d{2})[.,](\d{3})\s+-->\s+(?:(\d{2}):)?(\d{2}):(\d{2})[.,](\d{3})"
)
TAG_RE = re.compile(r"<[^>]+>")


def to_seconds(h, m, s, ms):
    return (int(h or 0) * 3600 + int(m) * 60 + int(s)) + int(ms) / 1000


def fmt_time(seconds):
    seconds = int(seconds)
    if seconds >= 3600:
        return f"{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"
    return f"{seconds // 60}:{seconds % 60:02d}"


def clean_text(lines):
    text = " ".join(line.strip() for line in lines)
    text = TAG_RE.sub("", text)
    return html.unescape(text).replace("♪", "").strip()


def parse_vtt(path):
    cues = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        match = TIME_RE.match(lines[i].strip())
        if not match:
            i += 1
            continue
        g = match.groups()
        start = to_seconds(g[0], g[1], g[2], g[3])
        end = to_seconds(g[4], g[5], g[6], g[7])
        i += 1
        text_lines = []
        while i < len(lines) and lines[i].strip():
            text_lines.append(lines[i])
            i += 1
        text = clean_text(text_lines)
        if text:
            cues.append({"start": start, "end": end, "text": text})
    return cues


def cmd_download(_args):
    if not shutil.which("yt-dlp"):
        sys.exit("yt-dlp not found. Install it first: pip install -U yt-dlp")
    SUBS_DIR.mkdir(exist_ok=True)
    cmd = [
        "yt-dlp", "--skip-download", "--yes-playlist",
        "--write-auto-subs", "--write-subs", "--sub-langs", "en", "--sub-format", "vtt",
        "--write-info-json", "-o", str(SUBS_DIR / "%(id)s.%(ext)s"),
        "--sleep-requests", "3", "--sleep-subtitles", "5",
        "--ignore-errors", "--retry-sleep", "10", "--fragment-retries", "3",
        PLAYLIST_URL,
    ]
    print("Fetching English captions for the whole playlist (captions only, no videos)...")
    print("Rate-limited? Wait a few minutes and re-run; existing files are skipped.")
    result = subprocess.run(cmd)
    sys.exit(result.returncode)


def cmd_index(_args):
    videos = []
    for vtt in sorted(SUBS_DIR.glob("*.vtt")):
        video_id = vtt.name.split(".")[0]
        title = video_id
        info = SUBS_DIR / f"{video_id}.info.json"
        if info.exists():
            title = json.loads(info.read_text(encoding="utf-8")).get("title") or video_id
        cues = parse_vtt(vtt)
        if not cues:
            print(f"warning: no captions parsed from {vtt.name}, skipped")
            continue
        videos.append({
            "id": video_id,
            "title": title,
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "cues": cues,
        })
        print(f"  {len(videos)}. {title} ({len(cues)} cues)")
    if not videos:
        sys.exit("No captions found. Run 'download' first (and check subs/ contains .vtt files).")
    INDEX_FILE.write_text(json.dumps(videos, ensure_ascii=False), encoding="utf-8")
    print(f"Indexed {len(videos)} videos -> {INDEX_FILE}")


def load_index():
    if not INDEX_FILE.exists():
        sys.exit("No index.json found. Run 'index' first.")
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))


def cmd_list(_args):
    for n, video in enumerate(load_index(), 1):
        duration = fmt_time(video["cues"][-1]["end"])
        print(f"{n:2d}. {video['title']} ({duration})\n    {video['url']}")


def cmd_search(args):
    query = " ".join(args.query.lower().split())
    words = query.split()
    results = []
    for video in load_index():
        if args.video and args.video.lower() not in video["title"].lower():
            continue
        for cue in video["cues"]:
            text = cue["text"]
            low = text.lower()
            phrase = query in low
            hits = sum(low.count(w) for w in words)
            if not phrase and hits < len(words):
                continue
            pos = low.find(query) if phrase else min(low.find(w) for w in words if w in low)
            results.append((0 if phrase else 1, -hits, video, cue, pos))
    results.sort(key=lambda r: (r[0], r[1], r[2]["title"], r[3]["start"]))
    if not results:
        print("No matches.")
        return
    for _phrasal, _hits, video, cue, pos in results[: args.limit]:
        text = cue["text"]
        lo, hi = max(0, pos - 60), min(len(text), pos + len(query) + 60)
        snippet = ("..." if lo > 0 else "") + text[lo:hi] + ("..." if hi < len(text) else "")
        link = f"{video['url']}&t={int(cue['start'])}"
        print(f"{video['title']}  [{fmt_time(cue['start'])}]\n{link}\n  {snippet}\n")
    print(f"{len(results)} match(es), showing {min(args.limit, len(results))}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("download", help="download English captions with yt-dlp")
    sub.add_parser("index", help="parse captions into a searchable index")
    sub.add_parser("list", help="list indexed videos")
    search = sub.add_parser("search", help="search transcripts")
    search.add_argument("query", help="words or phrase to find, e.g. 'score centering'")
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--video", help="only search titles containing this text")
    args = parser.parse_args()
    {"download": cmd_download, "index": cmd_index, "list": cmd_list, "search": cmd_search}[args.command](args)


if __name__ == "__main__":
    main()
