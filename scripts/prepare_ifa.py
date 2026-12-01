#!/usr/bin/env python3
"""Convert the IFA Spoken Language Corpus (Dutch) to the benchmark's labels.json format.

Source: IFA corpus, Institute of Phonetic Sciences, University of Amsterdam
(van Son et al. 2001). 8 speakers, hand-segmented phonemes with word tiers.
Each labelled sentence becomes one clip: ``audio/*.wav`` (16 kHz mono, the
head-mounted microphone) plus ``labels.json``.

    python scripts/prepare_ifa.py \
        --labels /path/to/Labels-sentences/sentences \
        --audio /path/to/unzipped/SLspeech-sentences-hm \
        --out /path/to/dutch_speech/ifa_nl

What goes where
- Words and times come from the ``WORDS`` tier of the ``.phoneme`` files.
- ``uh``/``eh`` are written ``[UH]`` and ``uhm``/``hm``/``mm`` ``[UM]`` in the
  verbatim transcript; a broken-off word ``ge*a`` becomes ``ge*``. The foreign
  (``*v``) and onomatopoeia (``*u``) marks are dropped.
- The labellers marked a word boundary they could not place with ``=``
  (``en=`` ``=die``). Sentences with such a boundary go to the split
  ``excluded_uncertain_boundary``; the words carry ``uncertain_start`` /
  ``uncertain_end``.
- Sentences whose word tier lacks a word of the orthographic transcript go to
  ``excluded_word_mismatch`` (the missing word's audio sits inside a neighbour).
- Word lists, syllable lists and pronunciation lists are skipped.
- The corpus does not annotate vocal sounds (``*`` marks any non-speech
  stretch), so none are labelled.
"""

from __future__ import annotations

import argparse
import difflib
import glob
import json
import os
import re
from collections import Counter

import soundfile as sf

TARGET_SR = 16000
STYLES = {
    "VI": "informal story",
    "VR": "retold story",
    "FR": "retold fixed text",
    "VT": "read own story",
    "FT": "read fixed text",
    "VS": "read sentences (own story)",
    "FS": "read sentences (fixed text)",
    "PS": "read pseudo-sentences",
}
FILLERS = {"uh": "[UH]", "eh": "[UH]", "uhm": "[UM]", "ehm": "[UM]", "hm": "[UM]", "mm": "[UM]"}
PUNCT = {".", ",", "?", "!", ":", ";", "..."}


def read_short_textgrid(path: str) -> dict:
    lines = [l.rstrip("\r\n") for l in open(path, encoding="latin-1")]
    i = 3
    n_tiers = int(lines[i + 3])
    i += 4
    tiers = {}
    for _ in range(n_tiers):
        name = lines[i + 1].strip('"')
        count = int(lines[i + 4])
        i += 5
        intervals = []
        for _ in range(count):
            intervals.append((float(lines[i]), float(lines[i + 1]), lines[i + 2][1:-1]))
            i += 3
        tiers[name] = intervals
    return tiers


def label_text(label: str) -> str:
    return label.rsplit("__", 1)[0] if "__" in label else label


def clean(token: str) -> str:
    return token.replace("''", "'").replace('""', "")


def word_entry(start: float, end: float, raw: str):
    """Timing entry for a WORDS-tier label, or None for an unclear (*x) word."""
    uncertain_start = raw.startswith("=")
    uncertain_end = raw.endswith("=")
    token = clean(raw.strip("="))
    code = ""
    m = re.search(r"\*([a-z]?)$", token)
    if m:
        code = m.group(1)
        token = token[: m.start()]
    if code == "x" or not token:
        return None
    low = token.lower()
    if low in FILLERS:
        entry = {"word": low, "transcript_form": FILLERS[low], "type": "f"}
    elif code == "a":
        entry = {"word": token, "transcript_form": token + "*", "type": "c"}
    else:
        entry = {"word": token, "transcript_form": token, "type": "w"}
    entry["starttime"] = round(start, 4)
    entry["endtime"] = round(end, 4)
    if uncertain_start:
        entry["uncertain_start"] = True
    if uncertain_end:
        entry["uncertain_end"] = True
    return entry


def norm(token: str) -> str:
    return re.sub(r"\*[a-z]?$", "", clean(token.strip("="))).lower()


def word_tier_misses_words(translit: list, words: list) -> bool:
    sm = difflib.SequenceMatcher(a=translit, b=words, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "delete" or (tag == "replace" and (i2 - i1) > (j2 - j1)):
            return True
    return False


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--labels", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mic", default="hm", choices=["hm", "fm"])
    args = ap.parse_args()

    import librosa

    os.makedirs(os.path.join(args.out, "audio"), exist_ok=True)
    labels = []
    stats = Counter()
    seen = set()
    for path in sorted(glob.glob(os.path.join(args.labels, "*", "phoneme", "*.phoneme"))):
        base = os.path.basename(path)[: -len(".phoneme")]
        sent_id, _, labeller = base.partition("_")
        m = re.match(r"([MF])(\d+)([A-Z])(\d)([A-Z]{2})", sent_id)
        if not m or m.group(5) not in STYLES:
            stats["skipped_style"] += 1
            continue
        if sent_id in seen:
            stats["duplicate_labelling"] += 1
            continue
        seen.add(sent_id)
        speaker = sent_id[: m.end(3)]
        wav = os.path.join(args.audio, speaker, f"{sent_id}_{args.mic}.aifc")
        if not os.path.exists(wav):
            stats["missing_audio"] += 1
            continue
        tiers = read_short_textgrid(path)
        raw_words = [(a, b, label_text(x)) for a, b, x in tiers["WORDS"]]
        spoken = [(a, b, x) for a, b, x in raw_words if x not in ("#", "*", "") and b > a]
        entries = [word_entry(a, b, x) for a, b, x in spoken]
        if not spoken:
            stats["empty"] += 1
            continue
        translit_text = " ".join(
            label_text(x) for _, _, x in tiers.get("TRANSLIT", []) if label_text(x).strip() not in ("#", "")
        )
        translit = [norm(t) for t in translit_text.split() if t not in PUNCT]
        sentence_text = " ".join(
            clean(label_text(x)).strip()
            for _, _, x in tiers.get("SENTENCE", [])
            if label_text(x).strip() not in ("#", "")
        )

        if any(e is None for e in entries):
            split = "excluded_unclear_word"
            entries = [e for e in entries if e is not None]
        elif word_tier_misses_words(translit, [norm(x) for _, _, x in spoken]):
            split = "excluded_word_mismatch"
        elif any(e.get("uncertain_start") or e.get("uncertain_end") for e in entries):
            split = "excluded_uncertain_boundary"
        else:
            split = "test"
        if not entries:
            stats["empty"] += 1
            continue

        audio, sr = sf.read(wav, dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        if abs(len(audio) / sr - raw_words[-1][1]) > 0.05:
            stats["audio_label_length_mismatch"] += 1
            continue
        clip = librosa.resample(audio, orig_sr=sr, target_sr=TARGET_SR, res_type="soxr_hq")
        cid = f"ifa_{sent_id}"
        rel = f"audio/{cid}.wav"
        sf.write(os.path.join(args.out, rel), clip, TARGET_SR, subtype="PCM_16")
        labels.append(
            {
                "id": cid,
                "audio": rel,
                "split": split,
                "language": "nl",
                "dataset_name": "ifa_nl",
                "speaker_id": speaker,
                "gender": "male" if m.group(1) == "M" else "female",
                "speaker_age": int(m.group(2)),
                "session": int(m.group(4)),
                "style_code": m.group(5),
                "speech_type": STYLES[m.group(5)],
                "labeller": labeller,
                "microphone": args.mic,
                "duration_in_s": round(len(clip) / TARGET_SR, 3),
                "verbatim_transcript": " ".join(e["transcript_form"] for e in entries),
                "transcript": " ".join(e["word"] for e in entries if e["type"] == "w"),
                "source_sentence": sentence_text,
                "timings": entries,
            }
        )
        stats[f"clips_{split}"] += 1
        stats[f"seconds_{split}"] += len(clip) / TARGET_SR
        if split == "test":
            stats["test_words"] += len(entries)
            stats["test_fillers"] += sum(e["type"] == "f" for e in entries)
            stats["test_cutoffs"] += sum(e["type"] == "c" for e in entries)
            stats[f"test_style_{m.group(5)}"] += 1

    with open(os.path.join(args.out, "labels.json"), "w", encoding="utf-8") as f:
        json.dump(labels, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: (round(v, 1) if isinstance(v, float) else v) for k, v in sorted(stats.items())}, indent=1))


if __name__ == "__main__":
    main()
