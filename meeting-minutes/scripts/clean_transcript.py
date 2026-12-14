#!/usr/bin/env python3
"""Normalise a meeting transcript into clean, merged speaker turns.

Meeting platforms export transcripts as caption files that split speech into
2-5 second fragments and repeat the speaker on every line. This script turns
them into one line per speaker turn, which is far easier to read and minute:

    [00:12:05] Sara Haddad: Thanks everyone. The first item is the budget...

Supported inputs (detected automatically):
  .vtt   WebVTT: Microsoft Teams (<v Name> tags), Zoom ("Name: text"),
         Google Meet, YouTube rolling captions
  .srt   SubRip, with or without "Name: text" prefixes
  .docx  Word exports (Teams, Otter, Fireflies, manual notes)
  .json  Whisper / pyannote, AssemblyAI, Fireflies-style segment lists
  .txt / .md / other text, in common layouts:
         "Name: text", "[00:01:02] Name: text",
         "Name  0:05" header lines followed by text (Otter, Teams),
         bare timestamp lines (Google Meet)

Usage:
  python clean_transcript.py meeting.vtt                  # print turns
  python clean_transcript.py meeting.vtt -o clean.txt     # write to a file
  python clean_transcript.py meeting.vtt --stats          # + summary on stderr
  python clean_transcript.py meeting.docx --no-timestamps --strip-fillers

Standard library only; Python 3.8 or newer. The text itself is never
rewritten, apart from optional filler removal and whitespace/markup cleanup.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import Dict, Iterable, List, Optional, Tuple

# --------------------------------------------------------------------------
# Patterns
# --------------------------------------------------------------------------

TS = r"\d{1,2}:\d{1,2}(?::\d{1,2})?(?:[.,]\d+)?"
ARROW_RE = re.compile(rf"^\s*({TS})\s*-->\s*({TS})")
TS_ONLY_RE = re.compile(rf"^\s*[\[(]?({TS})[\])]?\s*$")
TS_PREFIX_RE = re.compile(rf"^\s*[\[(]?({TS})[\])]?\s*[-–—|]?\s*(.+)$")
HEADER_RE = re.compile(
    rf"^\s*(.+?)\s*(?:[|\-–—•·]\s*)?[\[(]?({TS})[\])]?\s*$"
)
NAME_COLON_RE = re.compile(r"^\s*(?:[-–—>]+\s*)?([^\s:][^:]{0,58}?)\s*:\s+(.+)$")
VTAG_RE = re.compile(r"<v(?:\.[^\s>]*)?\s+([^>]+?)\s*>", re.IGNORECASE)
TAG_RE = re.compile(r"<[^>]*>")
FILLER_RE = re.compile(r"(?<![\w'])(?:u+m+|u+h+|e+r+m+|u+h+m+)(?![\w'])[,.]?\s*", re.IGNORECASE)
CUE_ID_RE = re.compile(r"^(?:\d+|[0-9a-fA-F-]{8,}(?:/\d+-\d+)?)$")
VTT_HEADER_RE = re.compile(r"^(?:WEBVTT|Kind:|Language:|X-TIMESTAMP)", re.IGNORECASE)

NAME_PARTICLES = {
    "al", "el", "bin", "ibn", "bint", "abu", "abd", "de", "del", "della", "da",
    "di", "du", "la", "le", "van", "von", "der", "den", "dos", "das", "do",
    "y", "e", "ul", "ben", "mc", "st",
}
NOT_NAMES = {
    "and", "but", "so", "the", "i", "we", "you", "it", "that", "this", "then",
    "okay", "ok", "yes", "no", "well", "um", "uh", "note", "notes", "item",
    "action", "actions", "decision", "decisions", "agenda", "re", "subject",
    "topic", "summary", "date", "time", "meeting", "transcript", "attendees",
    "http", "https", "www", "warning", "error", "todo",
}
GENERIC_SPEAKER_RE = re.compile(
    r"(speaker|spk|guest|participant|person|user|caller|unknown|interviewer|"
    r"interviewee|moderator|host|room|phone|dial|device|laptop|desktop|galaxy|pixel|android)",
    re.IGNORECASE,
)

DEVICE_LABEL_RE = re.compile(
    r"\b(?:i?phone|ipad|android|galaxy|pixel|samsung|huawei|laptop|desktop|macbook|"
    r"(?:conference|meeting|board|seminar)\s*room|room\s*\d+|dial[- ]?in|call[- ]?in|"
    r"polycom|zoom\s*room|teams\s*room)\b",
    re.IGNORECASE,
)
GENERIC_LABEL_RE = re.compile(
    r"^(?:speaker|spk|guest|participant|person|user|caller|unknown(?: speaker)?)"
    r"[\s_-]*\w{0,3}$",
    re.IGNORECASE,
)

TEXT_KEYS = ("text", "transcript", "sentence", "content", "utterance")
SPEAKER_KEYS = ("speaker", "speaker_name", "speakerName", "speaker_label",
                "speakerLabel", "name", "participant", "speaker_id")
START_KEYS = ("start", "start_time", "startTime", "start_ts", "begin",
              "offset", "startOffset", "timestamp")
END_KEYS = ("end", "end_time", "endTime", "end_ts", "stop")


@dataclass
class Segment:
    start: Optional[float]
    end: Optional[float]
    speaker: Optional[str]
    text: str


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------

def parse_ts(value: str) -> Optional[float]:
    try:
        parts = [float(p) for p in value.replace(",", ".").split(":")]
    except ValueError:
        return None
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return None


def fmt_ts(seconds: Optional[float]) -> str:
    if seconds is None:
        return ""
    s = int(seconds)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


def clean_text(text: str) -> str:
    text = html.unescape(TAG_RE.sub("", text))
    return re.sub(r"\s+", " ", text).strip()


def norm_name(name: str) -> str:
    name = clean_text(name).strip(" -–—>*[]")
    return re.sub(r"\s+", " ", name)


def looks_like_name(candidate: str) -> bool:
    """Heuristic: could this string be a speaker label?"""
    s = norm_name(candidate)
    if not s or len(s) > 60 or ":" in s:
        return False
    if s[-1] in ".?!,;" or any(ch in s for ch in "?!;\"=/\\"):
        return False
    words = s.split()
    if len(words) > 6:
        return False
    if any(ch.isdigit() for ch in s):
        if not (GENERIC_SPEAKER_RE.search(s) or re.search(r"\(\d+\)$", s)):
            return False
    first = words[0].lower().strip("()")
    if first in NOT_NAMES:
        return False
    for w in words:
        core = w.strip("()[]'’-")
        if not core:
            continue
        if core.endswith(".") and len(core) > 5:      # "Agreed." is not "Dr."
            return False
        letter = core[0]
        if letter.isalpha() and letter.lower() != letter.upper():   # cased script
            if letter.islower() and core.lower().rstrip(".") not in NAME_PARTICLES:
                camel = any(ch.isupper() for ch in core[1:])     # "iPhone"
                if not (camel or GENERIC_SPEAKER_RE.fullmatch(core)):
                    return False
        elif not letter.isalpha() and not letter.isdigit():
            return False
    return True


def read_text_file(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1")


def read_docx(path: Path) -> str:
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paragraphs = []
    for p in root.iter(w + "p"):
        parts = []
        for el in p.iter():
            if el.tag == w + "t" and el.text:
                parts.append(el.text)
            elif el.tag == w + "tab":
                parts.append("\t")
            elif el.tag in (w + "br", w + "cr"):
                parts.append("\n")
        paragraphs.append("".join(parts))
    return "\n".join(paragraphs)


# --------------------------------------------------------------------------
# Cue-based formats: VTT, SRT, Teams .docx with "0:0:0.0 --> 0:0:5.1" lines
# --------------------------------------------------------------------------

def split_cues(lines: List[str]) -> Tuple[List[str], List[dict]]:
    preamble: List[str] = []
    cues: List[dict] = []
    cur: Optional[dict] = None
    after_blank = False
    id_idx: Optional[int] = None
    skipping = False
    for raw in lines:
        line = raw.strip()
        if not line:
            after_blank, skipping = True, False
            continue
        if skipping:
            continue
        m = ARROW_RE.match(line)
        if m:
            if cur is None:
                if preamble and CUE_ID_RE.match(preamble[-1]):
                    preamble.pop()
            else:
                last = len(cur["lines"]) - 1
                if last >= 0 and (id_idx == last or CUE_ID_RE.match(cur["lines"][last])):
                    cur["lines"].pop()
                cues.append(cur)
            cur = {"start": parse_ts(m.group(1)), "end": parse_ts(m.group(2)), "lines": []}
            after_blank, id_idx = False, None
            continue
        if after_blank and re.match(r"^(NOTE|STYLE|REGION)\b", line):
            skipping, after_blank = True, False
            continue
        if cur is None:
            if not VTT_HEADER_RE.match(line):
                preamble.append(line)
        else:
            if after_blank:
                id_idx = len(cur["lines"])
            cur["lines"].append(line)
        after_blank = False
    if cur is not None:
        cues.append(cur)
    return preamble, cues


def cues_to_segments(cues: List[dict]) -> Tuple[List[Segment], str]:
    # Drop lines repeated from the previous cue (YouTube-style rolling captions).
    prev_last = None
    for cue in cues:
        cleaned = [l for l in cue["lines"]]
        if prev_last is not None and cleaned and clean_text(cleaned[0]) == prev_last:
            cleaned = cleaned[1:]
        cue["lines"] = cleaned
        if cleaned:
            prev_last = clean_text(cleaned[-1])
    cues = [c for c in cues if any(clean_text(l) for l in c["lines"])]
    n = len(cues) or 1

    # Decide how speakers are marked in this file.
    v_count = sum(1 for c in cues if VTAG_RE.search(" ".join(c["lines"])))
    colon_counts: Counter = Counter()
    for c in cues:
        for l in c["lines"]:
            m = NAME_COLON_RE.match(clean_text(l))
            if m and looks_like_name(m.group(1)):
                colon_counts[norm_name(m.group(1))] += 1
    nameline = [norm_name(c["lines"][0]) for c in cues
                if len(c["lines"]) >= 2 and looks_like_name(c["lines"][0])]

    if v_count >= 0.3 * n:
        mode = "speaker tags"
    elif sum(colon_counts.values()) >= 0.5 * n:
        mode = "Name: prefixes"
    elif len(nameline) >= 0.6 * n and len(set(nameline)) <= max(12, n // 4):
        mode = "speaker lines"
    else:
        mode = "no speaker labels"
    accepted = {k for k, v in colon_counts.items() if v >= 2} or set(colon_counts)

    segments: List[Segment] = []
    speaker: Optional[str] = None
    for c in cues:
        lines = c["lines"]
        if mode == "speaker tags":
            joined = " ".join(lines)
            m = VTAG_RE.search(joined)
            if m:
                speaker = norm_name(m.group(1))
            text = clean_text(joined)
            if text:
                segments.append(Segment(c["start"], c["end"], speaker, text))
        elif mode == "Name: prefixes":
            first = True
            for i, l in enumerate(lines):
                l = clean_text(l)
                m = NAME_COLON_RE.match(l)
                ok = m and (norm_name(m.group(1)) in accepted
                            or (i == 0 and looks_like_name(m.group(1))))
                if ok:
                    speaker, l = norm_name(m.group(1)), m.group(2)
                if l:
                    segments.append(Segment(c["start"] if first else None, c["end"], speaker, l))
                    first = False
        elif mode == "speaker lines":
            if len(lines) >= 2 and looks_like_name(lines[0]):
                speaker, body = norm_name(lines[0]), lines[1:]
            else:
                body = lines
            text = clean_text(" ".join(body))
            if text:
                segments.append(Segment(c["start"], c["end"], speaker, text))
        else:
            text = clean_text(" ".join(lines))
            if text:
                segments.append(Segment(c["start"], c["end"], None, text))
    return segments, mode


# --------------------------------------------------------------------------
# Line-based text formats
# --------------------------------------------------------------------------

def text_to_segments(text: str) -> Tuple[List[str], List[Segment], str]:
    lines = text.splitlines()
    if sum(1 for l in lines if ARROW_RE.match(l)) >= 2:
        preamble, cues = split_cues(lines)
        segments, mode = cues_to_segments(cues)
        return preamble, segments, mode

    nonempty = [l.strip() for l in lines if l.strip()]
    counts: Counter = Counter()
    for line in nonempty:
        m = TS_PREFIX_RE.match(line)
        rest = m.group(2) if m else line
        m2 = NAME_COLON_RE.match(rest)
        if m2 and looks_like_name(m2.group(1)):
            counts[norm_name(m2.group(1))] += 1
    min_count = 1 if len(nonempty) < 12 else 2
    accepted = {k for k, v in counts.items() if v >= min_count}
    colon_mode = sum(counts[k] for k in accepted) >= 0.2 * max(len(nonempty), 1)

    preamble: List[str] = []
    segments: List[Segment] = []
    speaker: Optional[str] = None
    pending: Optional[float] = None
    header_seen = False
    for line in nonempty:
        m = TS_ONLY_RE.match(line)
        if m:
            pending = parse_ts(m.group(1))
            continue
        m = HEADER_RE.match(line)
        if m and looks_like_name(m.group(1)):
            speaker, pending, header_seen = norm_name(m.group(1)), parse_ts(m.group(2)), True
            continue
        start, rest = None, line
        m = TS_PREFIX_RE.match(line)
        if m and parse_ts(m.group(1)) is not None:
            start, rest = parse_ts(m.group(1)), m.group(2)
        m2 = NAME_COLON_RE.match(rest)
        if colon_mode and m2 and norm_name(m2.group(1)) in accepted:
            speaker, rest = norm_name(m2.group(1)), m2.group(2)
        body = clean_text(rest)
        if not body:
            continue
        if start is None:
            start, pending = pending, None
        if speaker is None and not segments and start is None:
            preamble.append(body)        # title/date lines before the first speaker
            continue
        segments.append(Segment(start, None, speaker, body))

    if not segments and preamble:        # plain prose with no structure at all
        segments = [Segment(None, None, None, p) for p in preamble]
        preamble = []
    if colon_mode and header_seen:
        mode = "Name: prefixes and header lines"
    elif colon_mode:
        mode = "Name: prefixes"
    elif header_seen:
        mode = "speaker header lines"
    else:
        mode = "no speaker labels"
    return preamble, segments, mode


# --------------------------------------------------------------------------
# JSON exports
# --------------------------------------------------------------------------

def _find_segment_list(obj, depth: int = 0):
    if depth > 6:
        return None
    if isinstance(obj, list) and obj and isinstance(obj[0], dict):
        if any(isinstance(obj[0].get(k), str) for k in TEXT_KEYS):
            return obj
    if isinstance(obj, dict):
        preferred = ("utterances", "segments", "sentences", "results", "monologues",
                     "transcript", "entries", "items", "data")
        for key in preferred + tuple(k for k in obj if k not in preferred):
            if key in obj:
                found = _find_segment_list(obj[key], depth + 1)
                if found:
                    return found
    if isinstance(obj, list):
        for item in obj[:50]:
            found = _find_segment_list(item, depth + 1)
            if found:
                return found
    return None


def _first(d: dict, keys: Iterable[str]):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return None


def _to_seconds(value) -> Optional[float]:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        if re.fullmatch(r"\d+(?:\.\d+)?", value):
            return float(value)
        return parse_ts(value)
    return None


def json_to_segments(text: str) -> Tuple[List[Segment], str]:
    items = _find_segment_list(json.loads(text))
    if not items:
        raise ValueError("no list of transcript segments with a text field found in the JSON")
    rows = []
    for it in items:
        body = _first(it, TEXT_KEYS)
        if not isinstance(body, str) or not body.strip():
            continue
        spk = _first(it, SPEAKER_KEYS)
        if isinstance(spk, dict):
            spk = _first(spk, ("name", "label", "id"))
        if spk is not None:
            spk = str(spk).strip()
            if re.fullmatch(r"[A-Za-z]|\d+", spk):
                spk = f"Speaker {spk}"
        rows.append((_to_seconds(_first(it, START_KEYS)), _to_seconds(_first(it, END_KEYS)),
                     spk, clean_text(body)))
    durations = [e - s for s, e, _, _ in rows if s is not None and e is not None and e >= s]
    starts = [s for s, _, _, _ in rows if s is not None]
    in_ms = (durations and median(durations) > 60) or (not durations and starts and max(starts) > 36000)
    factor = 0.001 if in_ms else 1.0
    segments = [Segment(s * factor if s is not None else None,
                        e * factor if e is not None else None, spk, body)
                for s, e, spk, body in rows]
    mode = "speaker fields" if any(s.speaker for s in segments) else "no speaker labels"
    return segments, mode


# --------------------------------------------------------------------------
# Merging, stats and output
# --------------------------------------------------------------------------

def merge_turns(segments: List[Segment], strip_fillers: bool) -> List[Segment]:
    turns: List[Segment] = []
    last_text = None
    for seg in segments:
        text = seg.text
        if strip_fillers:
            text = FILLER_RE.sub("", text)
            text = re.sub(r"\s+([,.?!])", r"\1", re.sub(r"\s+", " ", text)).strip(" ,")
        if not text:
            continue
        if text == last_text and turns and turns[-1].speaker == seg.speaker:
            continue                      # duplicated caption
        last_text = text
        if turns and turns[-1].speaker == seg.speaker:
            turns[-1].text += " " + text
            if seg.end is not None:
                turns[-1].end = seg.end
            if turns[-1].start is None:
                turns[-1].start = seg.start
        else:
            turns.append(Segment(seg.start, seg.end, seg.speaker, text))
    return turns


def render(turns: List[Segment], preamble: List[str], timestamps: bool) -> str:
    out = []
    if preamble:
        out.extend(preamble)
        out.append("")
    for t in turns:
        prefix = f"[{fmt_ts(t.start)}] " if timestamps and t.start is not None else ""
        who = f"{t.speaker}: " if t.speaker else ""
        out.append(f"{prefix}{who}{t.text}")
    return "\n".join(out) + "\n"


def stats(turns: List[Segment], fmt: str, mode: str, in_lines: int) -> str:
    words: Dict[str, int] = Counter()
    counts: Dict[str, int] = Counter()
    for t in turns:
        key = t.speaker or "(no speaker label)"
        words[key] += len(t.text.split())
        counts[key] += 1
    total = sum(words.values()) or 1
    starts = [t.start for t in turns if t.start is not None]
    ends = [t.end for t in turns if t.end is not None] or starts
    lines = ["Transcript summary",
             f"  Format: {fmt} ({mode})"]
    if starts:
        mins = (max(ends) - min(starts)) / 60
        length = "under 1 min" if mins < 1 else f"about {round(mins)} min"
        lines.append(f"  Span: {fmt_ts(min(starts))} to {fmt_ts(max(ends))} ({length} of recording)")
    lines.append(f"  Input lines: {in_lines:,} | Speaker turns: {len(turns):,} | Words: {sum(words.values()):,}")
    lines.append("  Speakers by share of words:")
    for name, w in sorted(words.items(), key=lambda kv: -kv[1]):
        plural = "turn" if counts[name] == 1 else "turns"
        lines.append(f"    {name}: {w:,} words ({100 * w / total:.0f}%), {counts[name]} {plural}")
    if mode == "no speaker labels":
        lines.append("  Note: no speaker labels found. Identify speakers from context, "
                     "and don't attribute statements you can't place.")
    generic = [n for n in words if GENERIC_LABEL_RE.match(n)]
    if generic:
        lines.append(f"  Note: generic labels ({', '.join(sorted(generic)[:6])}) need mapping to real names.")
    devices = [n for n in words if DEVICE_LABEL_RE.search(n)]
    if devices:
        lines.append(f"  Note: device or room labels ({', '.join(sorted(devices)[:6])}): identify who was "
                     "speaking from context; a room label may cover several people.")
    return "\n".join(lines)


def detect_and_parse(path: Path) -> Tuple[List[str], List[Segment], str, str, int]:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        text, fmt = read_docx(path), "Word document"
    else:
        text = read_text_file(path)
        fmt = {".vtt": "WebVTT", ".srt": "SubRip", ".json": "JSON"}.get(suffix, "text")
    in_lines = text.count("\n") + 1
    stripped = text.lstrip("﻿ \n\r\t")
    if suffix == ".json" or (suffix not in (".vtt", ".srt", ".docx") and stripped[:1] in "[{"):
        try:
            segments, mode = json_to_segments(text)
            return [], segments, "JSON", mode, in_lines
        except (ValueError, json.JSONDecodeError):
            if suffix == ".json":
                raise
    if stripped.upper().startswith("WEBVTT"):
        fmt = "WebVTT"
    preamble, segments, mode = text_to_segments(text)
    return preamble, segments, fmt, mode, in_lines


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Normalise a meeting transcript (vtt, srt, docx, json, txt) into merged speaker turns.")
    ap.add_argument("transcript", help="path to the transcript file")
    ap.add_argument("-o", "--output", help="write the cleaned transcript here instead of stdout")
    ap.add_argument("--stats", action="store_true", help="print a summary (duration, speakers) to stderr")
    ap.add_argument("--no-timestamps", action="store_true", help="omit [hh:mm:ss] at the start of turns")
    ap.add_argument("--strip-fillers", action="store_true", help="remove um/uh/erm")
    args = ap.parse_args(argv)

    path = Path(args.transcript)
    if not path.is_file():
        print(f"error: file not found: {path}", file=sys.stderr)
        return 2
    try:
        preamble, segments, fmt, mode, in_lines = detect_and_parse(path)
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        print(f"error: could not read {path.name} as a Word document ({exc})", file=sys.stderr)
        return 1
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"error: could not parse {path.name}: {exc}", file=sys.stderr)
        return 1

    turns = merge_turns(segments, args.strip_fillers)
    if not turns:
        print("error: no transcript text found", file=sys.stderr)
        return 1
    output = render(turns, preamble, not args.no_timestamps)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
        sys.stdout.write(output)
    if args.stats:
        print(stats(turns, fmt, mode, in_lines), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
