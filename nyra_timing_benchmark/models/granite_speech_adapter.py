"""IBM Granite Speech 4.1 2B Plus ASR adapter with word-level timestamps.

In its timestamp mode the model writes a ``[T:N]`` tag after every word, where
``N`` is the word's end time in centiseconds modulo 1000 (a rollover every
10 s), and transcribes silences as ``_`` with their own end tag. A word
therefore starts where the previous word or silence ended. Requires
``transformers>=5.19`` (the checkpoint's weight layout) and ``soundfile``.

Decoding is greedy with ``repetition_penalty=1.0``. The model card recommends
2.0, but ``generate`` applies the penalty to the prompt tokens as well (the
end-of-text token and the ``[T:45]`` example in the prompt), which made the
model run past the end of the speech and garble the tags in our runs
(transformers 5.19.0 and 5.26.0).
"""

from __future__ import annotations

import re
from typing import List, Optional, Sequence, Tuple

from .base import TimingModel

SYSTEM_PROMPT = (
    "Knowledge Cutoff Date: April 2024.\nToday's Date: December 19, 2024.\n"
    "You are Granite, developed by IBM. You are a helpful AI assistant"
)
TS_PROMPT = (
    "<|audio|> Timestamps: Transcribe the speech. After each word, add a timestamp tag "
    "showing the end time in centiseconds, e.g. hello [T:45] world [T:82]"
)
SAMPLE_RATE = 16000
_TAG = re.compile(r"\[T:(\d+)\]")


def parse_timestamps(text: str) -> List[Tuple[str, float, float]]:
    """``_ [T:89] we [T:111] are [T:121]`` -> ``[("we", 0.89, 1.11), ("are", 1.11, 1.21)]``."""
    parts = _TAG.split(text)
    out: List[Tuple[str, float, float]] = []
    last_end = 0.0
    offset = 0.0
    for token, stamp in zip(parts[::2], parts[1::2]):
        end = float(stamp) / 100
        while end + offset < last_end:
            offset += 10.0
        start, last_end = last_end, end + offset
        word = token.strip()
        if word and word != "_":
            out.append((word, start, last_end))
    return out


class GraniteSpeechPlusModel(TimingModel):
    requires_transcript = False

    def __init__(
        self,
        pretrained_name: str = "ibm-granite/granite-speech-4.1-2b-plus",
        device: str = "cuda",
        tokens_per_second: int = 48,
        repetition_penalty: float = 1.0,
        name: str = "granite_speech_4.1_2b_plus",
    ):
        import torch
        from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

        self._torch = torch
        self.name = name
        self.device = device if device == "cuda" and torch.cuda.is_available() else "cpu"
        self.tokens_per_second = tokens_per_second
        self.repetition_penalty = repetition_penalty
        self._processor = AutoProcessor.from_pretrained(pretrained_name)
        self._tokenizer = self._processor.tokenizer
        self._model = AutoModelForSpeechSeq2Seq.from_pretrained(
            pretrained_name, device_map=self.device, dtype=torch.bfloat16
        ).eval()
        chat = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": TS_PROMPT},
        ]
        self._prompt = self._tokenizer.apply_chat_template(
            chat, tokenize=False, add_generation_prompt=True
        )
        self.raw_responses = {}

    def transcribe_raw(self, audio_path: str) -> str:
        import soundfile as sf

        torch = self._torch
        audio, sr = sf.read(audio_path, dtype="float32", always_2d=True)
        audio = audio.mean(axis=1)
        if sr != SAMPLE_RATE:
            from scipy.signal import resample_poly

            audio = resample_poly(audio, SAMPLE_RATE, sr).astype("float32")
        wav = torch.from_numpy(audio)[None]
        inputs = self._processor(
            self._prompt, wav, device=self.device, return_tensors="pt"
        ).to(self.device)
        max_new_tokens = max(256, int(self.tokens_per_second * wav.shape[-1] / SAMPLE_RATE))
        with torch.inference_mode():
            out = self._model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                num_beams=1,
                repetition_penalty=self.repetition_penalty,
            )
        new = out[0, inputs["input_ids"].shape[-1]:]
        return self._tokenizer.decode(new, add_special_tokens=False, skip_special_tokens=True)

    def predict(
        self,
        audio_path: str,
        transcript: Optional[str] = None,
        words: Optional[Sequence[str]] = None,
    ) -> List[Tuple[str, float, float]]:
        return parse_timestamps(self.transcribe_raw(audio_path))
