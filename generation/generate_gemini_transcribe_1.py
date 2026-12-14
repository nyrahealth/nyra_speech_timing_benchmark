#!/usr/bin/env python3
"""Generate word timings with the Gemini Transcribe 1 API.

``generate_content`` on ``gemini-transcribe-1`` with
``audio_transcription_config.word_timestamp=True`` returns force-aligned word
timings as ``words: [{word, start_offset, end_offset}]``, where the offsets are
duration strings such as ``"0.080s"``.

Reads ``GEMINI_API_KEY``.
"""

from __future__ import annotations

import argparse
import datetime as _dt
from pathlib import Path
from typing import Any, List, Optional, Tuple

from common import (
    add_common_args,
    load_env_file,
    require_key,
    run_provider,
)

PROVIDER_ID = "gemini_transcribe_1"
GEMINI_MODEL = "gemini-transcribe-1"

# BCP-47 hints from the Gemini Transcribe 1 supported-language table.
LANGUAGE_CODES = {
    "en": "en-US",
    "de": "de-DE",
    "es": "es-ES",
    "fr": "fr-FR",
    "it": "it-IT",
    "nl": "nl-NL",
    "pl": "pl-PL",
    "pt": "pt-PT",
    "ru": "ru-RU",
    "sv": "sv-SE",
}

MIME_TYPES = {
    ".wav": "audio/wav",
    ".mp3": "audio/mp3",
    ".flac": "audio/flac",
    ".m4a": "audio/m4a",
    ".ogg": "audio/ogg",
    ".aac": "audio/aac",
    ".webm": "audio/webm",
}


def _to_seconds(value: Any) -> Optional[float]:
    """Parse a protobuf duration ("0.080s"), timedelta or number into seconds."""
    if value is None:
        return None
    if isinstance(value, _dt.timedelta):
        return value.total_seconds()
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if text.endswith("s"):
        text = text[:-1]
    try:
        return float(text)
    except ValueError:
        return None


def build_transcriber(api_key: str, language: str):
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    language_code = LANGUAGE_CODES.get(language, language)

    def transcribe(audio_path: Path) -> Tuple[List[Tuple[str, float, float]], dict]:
        mime_type = MIME_TYPES.get(audio_path.suffix.lower(), "audio/wav")
        audio_bytes = audio_path.read_bytes()
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)],
            config=types.GenerateContentConfig(
                audio_transcription_config=types.AudioTranscriptionConfig(
                    word_timestamp=True,
                    language_codes=[language_code],
                ),
            ),
        )

        triples: List[Tuple[str, float, float]] = []
        raw_words: List[dict] = []
        detected_language = None
        texts: List[str] = []

        for part in getattr(response, "parts", None) or []:
            if getattr(part, "text", None):
                texts.append(part.text)
            transcription = getattr(part, "audio_transcription", None)
            if transcription is None:
                continue
            detected_language = (
                getattr(transcription, "language_code", None) or detected_language
            )
            for word in getattr(transcription, "words", None) or []:
                text = (getattr(word, "word", None) or "").strip()
                start = _to_seconds(getattr(word, "start_offset", None))
                end = _to_seconds(getattr(word, "end_offset", None))
                raw_words.append({"word": text, "start": start, "end": end})
                if not text or start is None or end is None:
                    continue
                if end < start:
                    start, end = end, start
                triples.append((text, start, end))

        raw = {
            "text": "".join(texts),
            "language_code": detected_language,
            "words": raw_words,
        }
        return triples, raw

    return transcribe


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_common_args(parser)
    parser.add_argument("--language", default="en")
    args = parser.parse_args()

    load_env_file()
    api_key = require_key("GEMINI_API_KEY", args.api_key)
    run_provider(PROVIDER_ID, build_transcriber(api_key, args.language), args)


if __name__ == "__main__":
    main()
