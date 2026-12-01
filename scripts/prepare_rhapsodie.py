#!/usr/bin/env python3
"""Convert the Rhapsodie corpus (spoken French) to the benchmark's labels.json format.

Source: https://rhapsodie.modyco.fr/ (CC BY-NC-SA 3.0 FR). 57 recordings with
phone/syllable/word TextGrids. This script cuts each recording into clips at
silent pauses and writes ``audio/*.wav`` (16 kHz mono) plus ``labels.json``.

    python scripts/prepare_rhapsodie.py \
        --src /path/to/Rhapsodie-French-corpus --out /path/to/french_speech/rhapsodie_fr

``--src`` must hold the unzipped ``Rhap-proso-all-textgrids`` and
``Rhap-sound-wav`` folders.

What goes where
- Words and times come from the ``word`` tier. A token that holds several words
  ("parce que") is split with the ``pivot`` tier when that tier times each word;
  otherwise it stays one timed unit and the clip is kept out of the test split.
- ``euh`` is written ``[UH]`` and ``mh``/``hm``/``hum``/``mm`` ``[UM]`` in the
  verbatim transcript; a broken-off word ``j~`` becomes ``j*``.
- Overlapping speech (speaker tier ``$L1-$L2``), unalignable stretches (``%``)
  and unintelligible words (``XXX``) are never part of a clip.
- The corpus does not annotate vocal sounds (laughter, breath, ...), so none
  are labelled.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
from collections import Counter

import numpy as np
import soundfile as sf

TARGET_SR = 16000
FILLERS = {"euh": "[UH]", "heu": "[UH]", "mh": "[UM]", "hm": "[UM]", "hum": "[UM]", "mm": "[UM]"}
PAUSE = "_"


def read_tiers(path: str) -> dict:
    text = open(path, encoding="utf-8", errors="replace").read()
    tiers = {}
    for m in re.finditer(
        r'class = "\w+"\s*\n\s*name = "([^"]*)"(.*?)(?=\n\s*item \[\d+\]:|\Z)', text, re.S
    ):
        intervals = re.findall(
            r'xmin = ([\d.]+)\s*\n\s*xmax = ([\d.]+)\s*\n\s*text = "((?:[^"]|"")*)"', m.group(2)
        )
        tiers[m.group(1)] = [(float(a), float(b), t.strip()) for a, b, t in intervals]
    return tiers


def resample(audio: np.ndarray, sr: int) -> np.ndarray:
    if sr == TARGET_SR:
        return audio
    import librosa

    return librosa.resample(audio, orig_sr=sr, target_sr=TARGET_SR, res_type="soxr_hq")


def split_multiword(start: float, end: float, label: str, pivot: list):
    """Per-word times for a multi-word token, or None if the pivot tier lacks them."""
    parts = label.split()
    inside = [p for p in pivot if p[0] >= start - 0.002 and p[1] <= end + 0.002 and p[2]]
    cleaned = []
    for a, b, t in inside:
        t = re.sub(r"\$L\d+\s*", "", t).strip()
        cleaned.append((a, b, t.lstrip("-")))
    if len(cleaned) != len(parts):
        return None
    joined = [re.sub(r"[-\s]", "", c[2]).lower() for c in cleaned]
    wanted = [re.sub(r"[-\s]", "", p).lower() for p in parts]
    if joined != wanted:
        return None
    return [(a, b, p) for (a, b, _), p in zip(cleaned, parts)]


def word_entry(start: float, end: float, raw: str) -> dict:
    raw = raw.strip().strip("_").lstrip("#")
    low = raw.lower()
    if low in FILLERS:
        return {"word": low, "transcript_form": FILLERS[low], "type": "f", "starttime": start, "endtime": end}
    if raw.endswith("~"):
        stem = raw[:-1]
        return {"word": stem, "transcript_form": stem + "*", "type": "c", "starttime": start, "endtime": end}
    return {"word": raw, "transcript_form": raw, "type": "w", "starttime": start, "endtime": end}


def build_units(tiers: dict):
    """Flat list of units: ('w', start, end, entry, flags) / ('p', ...) / ('x', ...)."""
    words = tiers.get("word") or tiers.get("words")
    pivot = tiers.get("pivot", [])
    overlap = [(a, b) for a, b, l in tiers.get("locuteur", []) if "-" in l or not l.startswith("$L")]
    speakers = [(a, b, l) for a, b, l in tiers.get("locuteur", [])]

    def in_overlap(a, b):
        return any(a < ob - 1e-4 and b > oa + 1e-4 for oa, ob in overlap)

    def speaker_at(t):
        for a, b, l in speakers:
            if a <= t < b:
                return l
        return ""

    units = []
    for a, b, label in words:
        if b <= a:
            continue
        if label in (PAUSE, ""):
            units.append(("x" if in_overlap(a, b) else "p", a, b, None, {}))
            continue
        if label == "%" or label.upper() == "XXX" or in_overlap(a, b):
            units.append(("x", a, b, None, {}))
            continue
        spk = speaker_at((a + b) / 2)
        if " " in label:
            pieces = split_multiword(a, b, label, pivot)
            if pieces is None:
                entry = word_entry(a, b, label)
                units.append(("w", a, b, entry, {"multiword": True, "speaker": spk}))
            else:
                for pa, pb, pw in pieces:
                    units.append(("w", pa, pb, word_entry(pa, pb, pw), {"speaker": spk}))
            continue
        units.append(("w", a, b, word_entry(a, b, label), {"speaker": spk}))
    return units


def make_chunks(units: list, max_len: float, min_pause: float, pad: float):
    """Cut clean stretches at pauses. Clip edges always sit inside a pause."""
    chunks = []
    stretch = []
    for u in units + [("x", 0, 0, None, {})]:
        if u[0] != "x":
            stretch.append(u)
            continue
        chunks.extend(_chunk_stretch(stretch, max_len, min_pause, pad))
        stretch = []
    return chunks


def _chunk_stretch(stretch: list, max_len: float, min_pause: float, pad: float):
    # Trim to the first/last pause so no clip starts or ends mid-speech.
    cut_points = [i for i, u in enumerate(stretch) if u[0] == "p" and u[2] - u[1] >= min_pause]
    if len(cut_points) < 2:
        return []
    out = []
    i = 0
    while i < len(cut_points) - 1:
        start_idx = cut_points[i]
        j = i + 1
        # extend while the clip stays under max_len
        while j + 1 < len(cut_points):
            nxt = stretch[cut_points[j + 1]]
            if min(nxt[1] + pad, nxt[2]) - max(stretch[start_idx][2] - pad, stretch[start_idx][1]) > max_len:
                break
            j += 1
        end_idx = cut_points[j]
        first, last = stretch[start_idx], stretch[end_idx]
        clip_start = max(first[2] - pad, (first[1] + first[2]) / 2 if i > 0 else first[1], first[1])
        clip_end = min(last[1] + pad, (last[1] + last[2]) / 2 if j < len(cut_points) - 1 else last[2], last[2])
        body = [u for u in stretch[start_idx + 1 : end_idx] if u[0] == "w"]
        if body and clip_end - clip_start <= max_len + 1e-6:
            out.append((clip_start, clip_end, body))
        i = j
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-len", type=float, default=20.0, help="Longest clip in seconds.")
    ap.add_argument("--min-pause", type=float, default=0.2, help="Shortest pause to cut at.")
    ap.add_argument("--pad", type=float, default=0.3, help="Silence kept around a clip.")
    ap.add_argument("--min-words", type=int, default=3)
    args = ap.parse_args()

    os.makedirs(os.path.join(args.out, "audio"), exist_ok=True)
    labels = []
    stats = Counter()
    grids = sorted(glob.glob(os.path.join(args.src, "Rhap-proso-all-textgrids", "*", "*.TextGrid")))
    for grid in grids:
        rec = re.search(r"Rhap-([A-Z]\d+)-Pro", grid).group(1)
        wav_path = os.path.join(args.src, "Rhap-sound-wav", f"Rhap-{rec}.wav")
        if not os.path.exists(wav_path):
            stats["missing_audio"] += 1
            continue
        audio, sr = sf.read(wav_path, dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        units = build_units(read_tiers(grid))
        stats["source_words"] += sum(u[0] == "w" for u in units)
        for n, (c0, c1, body) in enumerate(make_chunks(units, args.max_len, args.min_pause, args.pad)):
            if len(body) < args.min_words:
                stats["too_short"] += 1
                continue
            if c1 > len(audio) / sr:
                # A few TextGrids run past the end of the published audio.
                stats["beyond_audio_end"] += 1
                continue
            clip = resample(audio[int(round(c0 * sr)) : int(round(c1 * sr))], sr)
            cid = f"rhap_{rec}_{n:04d}"
            rel = f"audio/{cid}.wav"
            sf.write(os.path.join(args.out, rel), clip, TARGET_SR, subtype="PCM_16")
            timings = []
            for _, a, b, entry, _flags in body:
                e = dict(entry)
                e["starttime"] = round(a - c0, 4)
                e["endtime"] = round(b - c0, 4)
                timings.append(e)
            multiword = any(f.get("multiword") for *_, f in body)
            speakers = sorted({f.get("speaker", "") for *_, f in body} - {""})
            labels.append(
                {
                    "id": cid,
                    "audio": rel,
                    "split": "excluded_multiword" if multiword else "test",
                    "language": "fr",
                    "dataset_name": "rhapsodie_fr",
                    "recording": rec,
                    "speech_type": "dialogue" if rec.startswith("D") else "monologue",
                    "speakers": speakers,
                    "source_start_s": round(c0, 4),
                    "source_end_s": round(c1, 4),
                    "duration_in_s": round(len(clip) / TARGET_SR, 3),
                    "verbatim_transcript": " ".join(t["transcript_form"] for t in timings),
                    "transcript": " ".join(t["word"] for t in timings if t["type"] == "w"),
                    "timings": timings,
                }
            )
            stats["clips"] += 1
            stats["clips_test"] += not multiword
            stats["words"] += len(timings)
            stats["fillers"] += sum(t["type"] == "f" for t in timings)
            stats["cutoffs"] += sum(t["type"] == "c" for t in timings)
            stats["seconds"] += len(clip) / TARGET_SR
            stats["seconds_test"] += 0 if multiword else len(clip) / TARGET_SR

    with open(os.path.join(args.out, "labels.json"), "w", encoding="utf-8") as f:
        json.dump(labels, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: (round(v, 1) if isinstance(v, float) else v) for k, v in stats.items()}, indent=1))


if __name__ == "__main__":
    main()
