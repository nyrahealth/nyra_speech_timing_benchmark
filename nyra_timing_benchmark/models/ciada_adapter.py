"""Ciada adapter (Bill Sun, ``ciada``).

A small speech model reads the audio, two small networks score where each sound
starts and ends, and a dynamic program places the reference words. The models
(21 MB, ONNX) are inside the package and run on the CPU.

Only scored words are passed on: the event word ``laughter`` is left out, so the
aligner is not told where laughter is.

``tightened`` sets how edges next to a pause are marked. Its values were chosen on
seven Buckeye speakers that are not in this benchmark, and are the same for every
dataset: ``closure`` counts the silent part of a p, b, t, d, k or g after a pause
as part of the word, as Buckeye does.
"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from ..normalize import is_scored_word
from .base import TimingModel


class CiadaModel(TimingModel):
    name = "ciada"
    requires_transcript = True

    def __init__(self, language: str = "en"):
        try:
            import ciada
        except Exception as e:  # pragma: no cover - optional dep
            raise ImportError(
                f"ciada could not be imported ({type(e).__name__}: {e}). "
                "`pip install -e '.[ciada]'`."
            ) from e
        self._align = ciada.align
        self.language = language

    def predict(
        self,
        audio_path: str,
        transcript: Optional[str] = None,
        words: Optional[Sequence[str]] = None,
    ) -> List[Tuple[str, float, float]]:
        tokens = [w for w in (words or (transcript or "").split()) if is_scored_word(w)]
        if not tokens:
            return []
        result = self._align(audio_path, tokens, self.language).tightened(file_edge=0.07, start=0, closure=0.025)
        return [(w.text, float(w.start), float(w.end)) for w in result.words if w.start is not None]
