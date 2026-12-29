#!/usr/bin/env python3
"""Searchable transcripts for Nathan Lambert's YouTube channel.

Usage:
    python transcripts.py download [--channel]   # fetch English captions via yt-dlp
    python transcripts.py index                  # parse captions into transcripts.json
    python transcripts.py list                   # list indexed videos
    python transcripts.py search "query"         # full-text search with timestamps
    python transcripts.py get <video_id> <start> <end>  # extract a time range as text

Requires: yt-dlp (https://github.com/yt-dlp/yt-dlp). Standard library only otherwise.
Run all commands from the folder where you want subs/ and transcripts.json created.

The pre-built transcripts.json is committed to the repo so anyone who clones
can search immediately. Run 'download && index' to update it with new videos.

Note: YouTube rate-limits datacenter IPs, so 'download' usually needs to run
on a residential/local connection. 'index', 'list', 'search', and 'get' are offline.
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
CHANNEL_URL = "https://www.youtube.com/channel/UCayQjCHzSnqPszcHNMmfkSg/videos"
SUBS_DIR = Path("subs")
INDEX_FILE = Path("transcripts.json")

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


def parse_time(s):
    """Parse 'MM:SS' or 'HH:MM:SS' or raw seconds into seconds."""
    if ":" not in s:
        return float(s)
    parts = [float(p) for p in s.split(":")]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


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


def cmd_download(args):
    if not shutil.which("yt-dlp"):
        sys.exit("yt-dlp not found. Install it first: pip install -U yt-dlp")
    SUBS_DIR.mkdir(exist_ok=True)
    url = CHANNEL_URL if args.channel else PLAYLIST_URL
    scope = "entire channel" if args.channel else "course playlist"
    cmd = [
        "yt-dlp", "--skip-download", "--yes-playlist",
        "--write-auto-subs", "--write-subs", "--sub-langs", "en", "--sub-format", "vtt",
        "--write-info-json", "-o", str(SUBS_DIR / "%(id)s.%(ext)s"),
        "--sleep-requests", "3", "--sleep-subtitles", "5",
        "--ignore-errors", "--retry-sleep", "10", "--fragment-retries", "3",
        url,
    ]
    print(f"Fetching English captions for the {scope} (captions only, no videos)...")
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
        sys.exit(f"No {INDEX_FILE} found. Run 'index' first.")
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))


def cmd_list(_args):
    for n, video in enumerate(load_index(), 1):
        duration = fmt_time(video["cues"][-1]["end"])
        print(f"{n:2d}. {video['title']} ({duration})\n    {video['url']}")


def find_matches(videos, query, video_filter=None):
    """Return sorted list of (rank, -hits, video, cue_index, cue, pos) tuples."""
    query = " ".join(query.lower().split())
    words = query.split()
    results = []
    for video in videos:
        if video_filter and video_filter.lower() not in video["title"].lower():
            continue
        for idx, cue in enumerate(video["cues"]):
            text = cue["text"]
            low = text.lower()
            phrase = query in low
            hits = sum(low.count(w) for w in words)
            if not phrase and hits < len(words):
                continue
            pos = low.find(query) if phrase else min(low.find(w) for w in words if w in low)
            results.append((0 if phrase else 1, -hits, video, idx, cue, pos))
    results.sort(key=lambda r: (r[0], r[1], r[2]["title"], r[4]["start"]))
    return results


def cmd_search(args):
    videos = load_index()
    results = find_matches(videos, args.query, args.video)
    if not results:
        print("No matches." if not args.json else "[]")
        return

    if args.json:
        output = []
        for _rank, _hits, video, idx, cue, _pos in results[: args.limit]:
            entry = {
                "video_id": video["id"],
                "title": video["title"],
                "url": f"{video['url']}&t={int(cue['start'])}",
                "start": cue["start"],
                "end": cue["end"],
                "timestamp": fmt_time(cue["start"]),
                "text": cue["text"],
            }
            if args.context:
                cues = video["cues"]
                lo = max(0, idx - args.context)
                hi = min(len(cues), idx + args.context + 1)
                entry["context"] = [
                    {"start": c["start"], "end": c["end"], "text": c["text"]}
                    for c in cues[lo:hi]
                ]
            output.append(entry)
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return

    for _rank, _hits, video, idx, cue, pos in results[: args.limit]:
        text = cue["text"]
        lo, hi = max(0, pos - 60), min(len(text), pos + len(args.query) + 60)
        snippet = ("..." if lo > 0 else "") + text[lo:hi] + ("..." if hi < len(text) else "")
        link = f"{video['url']}&t={int(cue['start'])}"
        print(f"{video['title']}  [{fmt_time(cue['start'])}]\n{link}\n  {snippet}")
        if args.context:
            cues = video["cues"]
            ctx_lo = max(0, idx - args.context)
            ctx_hi = min(len(cues), idx + args.context + 1)
            for c in cues[ctx_lo:ctx_hi]:
                if c is cue:
                    continue
                marker = ">" if c["start"] < cue["start"] else " "
                print(f"  {marker} [{fmt_time(c['start'])}] {c['text']}")
        print()
    print(f"{len(results)} match(es), showing {min(args.limit, len(results))}.")


def cmd_get(args):
    videos = load_index()
    video = next((v for v in videos if v["id"] == args.video_id), None)
    if not video:
        sys.exit(f"Video '{args.video_id}' not found in index. Run 'list' to see available videos.")
    start = parse_time(args.start)
    end = parse_time(args.end)
    selected = [c for c in video["cues"] if c["start"] >= start and c["start"] < end]
    if not selected:
        sys.exit(f"No cues found between {args.start} and {args.end} in '{video['title']}'.")
    if args.json:
        print(json.dumps({
            "video_id": video["id"],
            "title": video["title"],
            "url": video["url"],
            "start": start,
            "end": end,
            "cues": selected,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"# {video['title']}")
        print(f"# {video['url']}&t={int(start)}")
        print(f"# {fmt_time(start)} – {fmt_time(end)}\n")
        for cue in selected:
            print(cue["text"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    dl = sub.add_parser("download", help="download English captions with yt-dlp")
    dl.add_argument("--channel", action="store_true", help="download entire channel instead of just the course playlist")

    sub.add_parser("index", help="parse captions into transcripts.json")
    sub.add_parser("list", help="list indexed videos")

    search = sub.add_parser("search", help="search transcripts")
    search.add_argument("query", help="words or phrase to find, e.g. 'score centering'")
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--video", help="only search titles containing this text")
    search.add_argument("--json", action="store_true", help="output structured JSON for agents")
    search.add_argument("--context", type=int, default=0, metavar="N", help="include N cues before/after each match")

    get = sub.add_parser("get", help="extract a time range from a video as text")
    get.add_argument("video_id", help="YouTube video ID (see 'list')")
    get.add_argument("start", help="start time, e.g. '34:00' or '2040'")
    get.add_argument("end", help="end time, e.g. '36:00' or '2160'")
    get.add_argument("--json", action="store_true", help="output structured JSON")

    args = parser.parse_args()
    {"download": cmd_download, "index": cmd_index, "list": cmd_list,
     "search": cmd_search, "get": cmd_get}[args.command](args)


if __name__ == "__main__":
    main()
