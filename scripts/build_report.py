#!/usr/bin/env python3
"""Build the leaderboard tables and the noise-robustness plot from stored results.

    python scripts/build_report.py            # writes docs/RESULTS.md and the figures in docs/
    python scripts/build_report.py --headline # also updates the README tables in place

Inputs: ``results_full/`` (local systems), ``results_api/`` (hosted APIs),
``results_robustness/`` (TIMIT + Gaussian noise) and ``results_speed/``.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
from typing import Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS = [("buckeye", "Buckeye (conversational)"),
            ("fluency_bank_stutter", "FluencyBank (stuttered speech)"),
            ("timit", "TIMIT (read speech)")]
COLLARS = ["25ms", "50ms", "100ms", "200ms"]
SNRS = [None, 30.0, 20.0, 10.0, 5.0, 0.0]

# Result-file model name prefix -> public display name.
NAMES = {
    "mfa-english_mfa-beam400-4000": "mfa_widebeam",
    "mfa-english_us_arpa-beam400-4000": "mfa_arpa_widebeam",
    "mfa-english_us_arpa": "mfa_arpa",
    "mwa-buckeye": "mwa_buckeye", "mwa-timit": "mwa_timit",
    "nyra_fa-nyra_forced_aligner_en": "nyra_fa_wavlm",  # first English model, superseded by 0.3.0
    "nyra_fa-": "nyra_fa", "nyra_fa_pro-": "nyra_fa_pro", "qwen_fa-": "qwen_fa",
    "mfa-": "mfa", "ctc_segmentation-": "ctc_segmentation", "nemo_fa-": "nemo_fa",
    "crisperwhisper-transformers-large-v2_verbatimize_longform_with_timing_release":
        "crisperwhisper_2.0_large",
    "whisperx-": "whisperx", "canary-": "canary", "fusealign-": "fusealign",
}
# Speed comes from the deployment backend where it differs from the scored one.
SPEED_FILE_OVERRIDE = {
    "crisperwhisper_2.0_large":
        "speed_crisperwhisper-ct2-large-v2_verbatimize_longform_with_timing_release_buckeye.json",
    # Timed (H100) with the cjkft-step2500 weights; ns4-step60000 and v2 are the same network.
    "fusealign": "speed_fusealign-multilingual-cjkft-step2500_buckeye.json",
}
# Public label: system name plus the company behind it.
LABELS = {
    "elevenlabs_fa": "Cue (ElevenLabs)",
    "mfa": "`mfa` (MFA 3.3.9, `english_mfa` 3.1.0, default beam)",
    "mfa_widebeam": "`mfa` (MFA 3.3.9, `english_mfa` 3.1.0, wide beam)",
    "mfa_arpa": "`mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, default beam)",
    "mfa_arpa_widebeam": "`mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, wide beam)",
    "nyra_fa": "`nyra_fa` (nyra labs)",
    "crisperwhisper_2.0_large": "`crisperwhisper_2.0_large` (nyra labs)",
    "qwen_fa": "`qwen_fa` (Qwen)",
    "mms_fa": "`mms_fa` (Meta)",
    "fusealign": "`fusealign` (Zyphra)",
    "ciada": "`ciada` (Bill Sun)",
    "mwa_buckeye": "`mwa_buckeye` (MLSpeech)",
    "mwa_timit": "`mwa_timit` (MLSpeech)",
    "olign_v1": "`olign_v1.2.2` (Olewave)",
    "nemo_fa": "`nemo_fa` (NVIDIA)",
    "canary": "`canary` (NVIDIA)",
    "cohere_transcribe_2_nano_fa": "`cohere_transcribe_2_nano_fa` (Cohere)",
    "cohere_transcribe_2_fa": "`cohere_transcribe_2_fa` (Cohere)",
    "cohere_transcribe_2_nano_asr": "`cohere_transcribe_2_nano_asr` (Cohere)",
    "cohere_transcribe_2_asr": "`cohere_transcribe_2_asr` (Cohere)",
    "nemotron_transcribe": "`nemotron_transcribe` (NVIDIA)",
    "granite_speech_4.1_2b_plus": "`granite_speech_4.1_2b_plus` (IBM)",
    "fish_transcribe_1_pro": "`fish_transcribe_1_pro` (Fish Audio)",
    "xai_grok_stt": "`xai_grok_stt` (xAI)",
    "mai_transcribe_2": "`mai_transcribe_2` (Microsoft)",
    "mai_transcribe_2.5": "`mai_transcribe_2.5` (Microsoft)",
    "assemblyai_u35_pro": "`assemblyai_u35_pro` (AssemblyAI)",
    "assemblyai_u2_disfl": "`assemblyai_u2_disfl` (AssemblyAI)",
    "cartesia_ink_whisper": "`cartesia_ink_whisper` (Cartesia)",
    "gemini_transcribe_1": "`gemini_transcribe_1` (Google)",
    "deepgram_nova3": "`deepgram_nova3` (Deepgram)",
}
# Rows left out of the README headline (kept in docs/RESULTS.md).
NOT_IN_HEADLINE = {"assemblyai_u2_disfl"}
# Rows left out of every report.
EXCLUDED = {"nyra_fa_pro", "nyra_fa_wavlm"}


def display(model: str) -> str:
    for prefix, name in NAMES.items():
        if model == prefix or model.startswith(prefix):
            return name
    return model


PLOT_LABELS = {
    "mfa": "mfa english_mfa (default beam)",
    "mfa_widebeam": "mfa english_mfa (wide beam)",
    "mfa_arpa": "mfa english_us_arpa (default beam)",
    "mfa_arpa_widebeam": "mfa english_us_arpa (wide beam)",
}


def label(name: str, markdown: bool = True) -> str:
    if not markdown and name in PLOT_LABELS:
        return PLOT_LABELS[name]
    text = LABELS.get(name, f"`{name}`")
    return text if markdown else text.replace("`", "")


def load(path: str) -> Dict:
    with open(path) as f:
        return json.load(f)


def clean_rows(dataset: str) -> List[Dict]:
    rows = []
    for d in ("results_full", "results_api"):
        for p in glob.glob(os.path.join(ROOT, d, f"*_{dataset}.json")):
            r = load(p)
            if "overall" not in r or "crisperwhisper-ct2" in r["model"]:
                continue
            o, md = r["overall"], r.get("metadata") or {}
            name = display(r["model"])
            if name in EXCLUDED:
                continue
            rows.append({
                "name": name,
                "aligner": md.get("system_type") == "forced_aligner",
                "hosted": md.get("deployment") == "hosted_api",
                "recall": o["word_recall"],
                "mae": o["mae_ms"]["overall"],
                "medae": o["median_ae_ms"]["overall"],
                "miou": o["miou"],
                "acc": {c: o["f1_matched"][c]["f1"] for c in COLLARS},
                "f1": {c: o["f1_standard"][c]["f1"] for c in COLLARS},
                "rtf": speed(name, r["model"]),
            })
    return rows


def speed(name: str, model: str) -> Optional[float]:
    fname = SPEED_FILE_OVERRIDE.get(name, f"speed_{model}_buckeye.json")
    p = os.path.join(ROOT, "results_speed", fname)
    return load(p)["rtf"] if os.path.exists(p) else None


def pct(x: float) -> str:
    return f"{100 * x:.1f}"


def fmt_speed(rtf: Optional[float]) -> str:
    if rtf is None:
        return "–"
    x = 1 / rtf
    return f"{x:.0f}×" if x >= 10 else f"{x:.1f}×"


def kind(r: Dict) -> str:
    return "hosted API" if r["hosted"] else "local"


def system_type(r: Dict) -> str:
    return "forced aligner" if r["aligner"] else "ASR system"


def acc_table(rows: List[Dict], headline: bool) -> str:
    rows = [r for r in rows if not (headline and r["name"] in NOT_IN_HEADLINE)]
    out = ["| System | Type | Deployment | Word recall | MAE (ms) | mIoU | Acc@25ms | Acc@50ms "
           "| Acc@100ms | Acc@200ms | Speed (× real time) |",
           "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in sorted(rows, key=lambda r: -r["acc"]["50ms"]):
        accs = " | ".join(pct(r["acc"][c]) for c in COLLARS)
        out.append(f"| {label(r['name'])} | {system_type(r)} | {kind(r)} | {pct(r['recall'])} "
                   f"| {r['mae']:.1f} | {pct(r['miou'])} | {accs} | {fmt_speed(r['rtf'])} |")
    out.append("")
    return "\n".join(out)


TYPES = [(True, "fa", "Forced aligners"), (False, "asr", "ASR systems")]


def readme_acc_table(rows: List[Dict], aligner: bool) -> str:
    """README leaderboard table for one system type (forced aligners or ASR systems)."""
    rows = [r for r in rows if r["aligner"] == aligner and r["name"] not in NOT_IN_HEADLINE]
    out = ["| System | Deployment | Word recall | MAE (ms) | mIoU | Acc@25ms | Acc@50ms "
           "| Acc@100ms | Acc@200ms | Speed (× real time) |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in sorted(rows, key=lambda r: -r["acc"]["50ms"]):
        accs = " | ".join(pct(r["acc"][c]) for c in COLLARS)
        out.append(f"| {label(r['name'])} | {kind(r)} | {pct(r['recall'])} "
                   f"| {r['mae']:.1f} | {pct(r['miou'])} | {accs} | {fmt_speed(r['rtf'])} |")
    return "\n".join(out)


def f1_table(rows: List[Dict]) -> str:
    out = ["| System | Type | Deployment | Word recall | MedAE (ms) | F1@25ms | F1@50ms | F1@100ms "
           "| F1@200ms |",
           "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in sorted(rows, key=lambda r: -r["f1"]["50ms"]):
        f1s = " | ".join(pct(r["f1"][c]) for c in COLLARS)
        out.append(f"| {label(r['name'])} | {system_type(r)} | {kind(r)} | {pct(r['recall'])} "
                   f"| {r['medae']:.1f} | {f1s} |")
    return "\n".join(out)


def noise_rows() -> Dict[str, Dict]:
    data: Dict[str, Dict] = {}
    for p in glob.glob(os.path.join(ROOT, "results_robustness", "*.json")):
        r = load(p)
        if "overall" not in r:
            continue
        snr = (r.get("condition") or {}).get("snr_db")
        o = r["overall"]
        if display(r["model"]) in EXCLUDED:
            continue
        data.setdefault(display(r["model"]), {})[snr] = {
            "f1": o["f1_standard"]["50ms"]["f1"],
            "f1_100": o["f1_standard"]["100ms"]["f1"],
            "acc": o["f1_matched"]["50ms"]["f1"],
            "recall": o["word_recall"],
        }
    return data


def noise_table(data: Dict[str, Dict], key: str, names: Optional[set] = None) -> str:
    """One row per system; ``names`` restricts the table to those systems."""
    head = " | ".join("clean" if s is None else f"{s:.0f} dB" for s in SNRS)
    out = [f"| System | {head} |", "| --- |" + " ---: |" * len(SNRS)]
    for name in sorted(data, key=lambda n: -data[n].get(None, {}).get("f1", 0)):
        if names is not None and name not in names:
            continue
        vals = [pct(data[name][s][key]) if s in data[name] else "–" for s in SNRS]
        out.append(f"| {label(name)} | " + " | ".join(vals) + " |")
    return "\n".join(out)


# Label offsets (points) that keep neighbouring annotations apart.
SPEED_LABEL_OFFSET = {
    "nyra_fa": (-8, 0, "right"), "qwen_fa": (7, 0, "left"),
    "ctc_segmentation": (7, 0, "left"), "nemo_fa": (7, 0, "left"),
    "elevenlabs_fa": (7, -6, "left"), "mfa": (7, 0, "left"), "mfa_widebeam": (-4, -10, "left"),
    "mfa_arpa": (-4, -10, "left"), "mfa_arpa_widebeam": (7, 0, "left"),
    "fish_transcribe_1_pro": (-6, 6, "right"), "crisperwhisper_2.0_large": (7, 0, "left"),
    "xai_grok_stt": (-6, 4, "right"), "mai_transcribe_2": (-7, 0, "right"),
    "assemblyai_u35_pro": (7, 0, "left"), "cartesia_ink_whisper": (-7, 0, "right"),
    "deepgram_nova3": (7, 0, "left"), "whisperx": (-7, 0, "right"),
    "canary": (7, 0, "left"), "olign_v1": (7, -5, "left"), "mwa_buckeye": (7, 0, "left"),
    "mwa_timit": (7, 0, "left"), "mms_fa": (7, -6, "left"), "fusealign": (7, 0, "left"),
}


def speed_plot(rows: List[Dict], path: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    style = {
        "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix", "font.size": 9, "axes.labelsize": 10,
        "axes.titlesize": 10.5, "axes.linewidth": 0.8, "xtick.direction": "out",
        "ytick.direction": "out", "xtick.major.width": 0.8, "ytick.major.width": 0.8,
        "legend.frameon": False,
    }
    colors = {True: "#0072B2", False: "#D55E00"}
    markers = {True: "o", False: "s"}
    with plt.rc_context(style):
        fig, ax = plt.subplots(figsize=(6.8, 4.4), dpi=200)
        ax.axvline(1, color="0.55", lw=0.8, ls=(0, (4, 3)), zorder=1)
        ax.text(1.06, 0.985, "real time", transform=ax.get_xaxis_transform(), rotation=90,
                va="top", ha="left", fontsize=7.5, color="0.45")
        for r in rows:
            if not r["rtf"]:
                continue
            x, y, c = 1 / r["rtf"], r["mae"], colors[r["aligner"]]
            ax.scatter(x, y, s=42, marker=markers[r["aligner"]], zorder=3, linewidths=1.1,
                       edgecolors=c, facecolors="white" if r["hosted"] else c)
            dx, dy, ha = SPEED_LABEL_OFFSET.get(r["name"], (8, -3, "left"))
            weight = "bold" if r["name"] == "nyra_fa" else "normal"
            ax.annotate(label(r["name"], markdown=False), (x, y),
                        xytext=(dx, dy), textcoords="offset points", ha=ha, va="center",
                        fontsize=7, color="0.15", weight=weight)

        ax.set_xscale("log")
        ax.set_xlim(0.2, 1500)
        ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1000]))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}" + r"$\times$"))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_ylim(155, 10)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(which="major", color="0.88", lw=0.6)
        ax.grid(which="minor", axis="x", color="0.94", lw=0.4)
        ax.set_axisbelow(True)
        ax.set_xlabel(r"Processing speed ($\times$ real time, single clip, log scale)")
        ax.set_ylabel("Mean absolute boundary error (ms)")
        ax.set_title("Word-boundary error vs. speed on Buckeye (upper right is better)",
                     loc="left")
        ax.annotate("", xy=(0.975, 0.07), xytext=(0.86, 0.07), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color="0.5", lw=0.8))
        ax.annotate("", xy=(0.975, 0.2), xytext=(0.975, 0.07), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color="0.5", lw=0.8))
        ax.text(0.955, 0.1, "better", transform=ax.transAxes, ha="right", va="bottom",
                fontsize=7.5, style="italic", color="0.4")

        handles = [
            Line2D([], [], ls="", marker="o", ms=6, mfc=colors[True], mec=colors[True],
                   label="Forced aligner"),
            Line2D([], [], ls="", marker="s", ms=6, mfc=colors[False], mec=colors[False],
                   label="ASR system"),
            Line2D([], [], ls="", marker="o", ms=6, mfc="0.35", mec="0.35", label="Local"),
            Line2D([], [], ls="", marker="o", ms=6, mfc="white", mec="0.35", label="Hosted API"),
        ]
        ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.2, 0.2), fontsize=7.5, ncol=2,
                  handletextpad=0.3, columnspacing=1.0)
        fig.tight_layout()
        fig.savefig(path, bbox_inches="tight")
        fig.savefig(os.path.splitext(path)[0] + ".pdf", bbox_inches="tight")
        plt.close(fig)


# ---------------------------------------------------------------------------
# README figures (light and dark variants)
# ---------------------------------------------------------------------------

THEMES = {
    "light": {"bg": "#ffffff", "ink": "#0a1650", "ink2": "#434c66", "ink3": "#6f758c",
              "grid": "#e6e8f0", "band": "#f6f7fb", "aligner": "#2f46ff", "asr": "#e8590c",
              "series": ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]},
    "dark": {"bg": "#0d1117", "ink": "#eef0fa", "ink2": "#b9bfd6", "ink3": "#8c93ad",
             "grid": "#242a45", "band": "#161b2c", "aligner": "#5e6cff", "asr": "#d95926",
             "series": ["#3987e5", "#d95926", "#199e70", "#c98500", "#d55181", "#008300"]},
}
SHORT_LABELS = {"mfa": "mfa", "mfa_widebeam": "mfa wide", "mfa_arpa": "mfa arpa",
                "mfa_arpa_widebeam": "mfa arpa wide", "elevenlabs_fa": "Cue",
                "olign_v1": "olign_v1.2.2"}
OWN = {"nyra_fa", "crisperwhisper_2.0_large"}


def family(name: str) -> str:
    """Configurations of one system share a family (the four MFA rows)."""
    return "mfa" if name.startswith("mfa") else name


def _rc(t: Dict) -> Dict:
    return {"font.family": "sans-serif", "font.sans-serif": ["DM Sans", "DejaVu Sans"],
            "font.size": 9, "text.color": t["ink2"], "axes.edgecolor": t["grid"],
            "axes.labelcolor": t["ink2"], "xtick.color": t["ink3"], "ytick.color": t["ink3"],
            "figure.facecolor": t["bg"], "axes.facecolor": t["bg"], "savefig.facecolor": t["bg"]}


def accuracy_speed_plot(rows: List[Dict], path: str, theme: str = "light",
                        figsize=(8.6, 5.1), dpi: float = 200,
                        title: Optional[str] = None) -> None:
    """Acc@50ms against speed on Buckeye, one point per row."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, NullFormatter

    t = THEMES[theme]
    rows = sorted((r for r in rows if r["rtf"]), key=lambda r: -r["acc"]["50ms"])
    with plt.rc_context(_rc(t)):
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        ax.set_xscale("log")
        ax.set_xlim(0.2, 1500)
        y0 = 0
        ax.set_ylim(y0, 100)
        ax.axvspan(0.2, 1, color=t["band"], zorder=0, lw=0)
        ax.axvline(1, color=t["ink3"], lw=0.8, ls=(0, (3, 4)), zorder=1)
        ax.text(0.23, y0 + 0.03 * (100 - y0), "slower than\nreal time", fontsize=7.5,
                color=t["ink3"], linespacing=1.3)
        ax.text(1380, y0 + 0.03 * (100 - y0), "upper right is better", fontsize=7.5, color=t["ink3"], ha="right",
                style="italic")
        ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1000]))
        ax.set_xticklabels(["1×\n1 h of audio in 1 h", "10×\nin 6 min", "100×\nin 36 s",
                            "1000×\nin 3.6 s"])
        ax.set_xlabel("Speed (times faster than real time, log scale)")
        ax.xaxis.set_minor_formatter(NullFormatter())
        yticks = [v for v in (0, 20, 40, 60, 80, 100) if v >= y0]
        ax.set_yticks(yticks)
        ax.set_yticklabels([f"{v}%" for v in yticks])
        ax.tick_params(axis="both", length=0, pad=6)
        ax.tick_params(axis="x", which="minor", length=3, color=t["grid"])
        ax.grid(which="major", color=t["grid"], lw=0.7)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.set_title(title or "Words timed within 50 ms (Acc@50ms) against speed, Buckeye",
                     loc="left", color=t["ink"], fontsize=11, fontweight="bold", pad=30)

        for r in rows:
            c = t["aligner"] if r["aligner"] else t["asr"]
            ax.scatter(1 / r["rtf"], 100 * r["acc"]["50ms"], s=52,
                       marker="o" if r["aligner"] else "s", zorder=3,
                       linewidths=1.6 if r["hosted"] else 1.0,
                       edgecolors=c if r["hosted"] else t["bg"],
                       facecolors=t["bg"] if r["hosted"] else c)

        # Labels: best systems first; each tries right, left, above, below of its point.
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        pts = {r["name"]: ax.transData.transform((1 / r["rtf"], 100 * r["acc"]["50ms"]))
               for r in rows}
        taken = [(x - 9, y - 9, x + 9, y + 9) for x, y in pts.values()]
        frame = ax.get_window_extent(renderer)
        rt = ax.transData.transform((1, y0))[0]  # keep labels off the real-time line
        taken.append((rt - 3, frame.y0, rt + 3, frame.y1))
        for r in rows:
            x, y = pts[r["name"]]
            own = r["name"] in OWN
            for dx, dy, ha, va in ((8, 0, "left", "center"), (-8, 0, "right", "center"),
                                   (0, 8, "center", "bottom"), (0, -8, "center", "top")):
                txt = ax.annotate(SHORT_LABELS.get(r["name"], r["name"]),
                                  (1 / r["rtf"], 100 * r["acc"]["50ms"]), xytext=(dx, dy),
                                  textcoords="offset points", ha=ha, va=va, fontsize=7.5,
                                  color=t["ink"] if own or r["acc"]["50ms"] >= 0.6 else t["ink2"],
                                  fontweight="bold" if own else "normal", zorder=4)
                b = txt.get_window_extent(renderer)
                box = (b.x0 - 2, b.y0 - 2, b.x1 + 2, b.y1 + 2)
                inside = box[0] > frame.x0 and box[2] < frame.x1 and box[1] > frame.y0
                if inside and not any(box[0] < o[2] and box[2] > o[0] and box[1] < o[3]
                                      and box[3] > o[1] for o in taken):
                    taken.append(box)
                    break
                txt.remove()

        handles = [
            Line2D([], [], ls="", marker="o", ms=6.5, mfc=t["aligner"], mec=t["aligner"],
                   label="Forced aligner"),
            Line2D([], [], ls="", marker="s", ms=6, mfc=t["asr"], mec=t["asr"],
                   label="ASR system"),
            Line2D([], [], ls="", marker="o", ms=6, mfc=t["bg"], mec=t["ink3"], mew=1.5,
                   label="Hollow = hosted API"),
        ]
        ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(-0.012, 1.0), ncol=3,
                  frameon=False, fontsize=8, handletextpad=0.2, columnspacing=1.2,
                  labelcolor=t["ink2"], borderaxespad=0.3)
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)


def noise_plot(data: Dict[str, Dict], path: str, theme: str = "light", top: int = 6) -> None:
    """F1@50ms from clean to 0 dB SNR for the best systems (best configuration each)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = THEMES[theme]
    best: Dict[str, str] = {}
    for name in sorted(data, key=lambda n: -data[n].get(None, {}).get("f1", 0)):
        best.setdefault(family(name), name)
    names = list(best.values())[:top]
    with plt.rc_context(_rc(t)):
        fig, ax = plt.subplots(figsize=(8.6, 4.2), dpi=200)
        xs = list(range(len(SNRS)))
        ends = []
        for i, name in enumerate(names):
            ys = [100 * data[name][s]["f1"] for s in SNRS]
            ax.plot(xs, ys, color=t["series"][i], lw=2, marker="o", ms=5,
                    mec=t["bg"], mew=1.2, zorder=3, solid_capstyle="round")
            ends.append([ys[-1], name, t["series"][i]])
        # Direct labels at the right end, pushed apart so they do not overlap.
        ends.sort(key=lambda e: e[0])
        pos = []
        for y, _, _ in ends:
            pos.append(max(y, pos[-1] + 5.5) if pos else y)
        for (y, name, c), ly in zip(ends, pos):
            ax.plot([xs[-1] + 0.06, xs[-1] + 0.2], [y, ly], color=c, lw=0.8)
            ax.text(xs[-1] + 0.24, ly, SHORT_LABELS.get(name, name), va="center", fontsize=8,
                    color=t["ink"], fontweight="bold" if name in OWN else "normal")
        ax.set_xlim(-0.2, xs[-1] + 1.35)
        ax.set_ylim(0, 100)
        ax.set_xticks(xs)
        ax.set_xticklabels(["clean" if s is None else f"{s:.0f} dB" for s in SNRS])
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.set_yticklabels([f"{v}%" for v in (0, 20, 40, 60, 80, 100)])
        ax.tick_params(axis="both", length=0, pad=6)
        ax.grid(axis="y", color=t["grid"], lw=0.7)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.set_xlabel("Signal-to-noise ratio (white Gaussian noise, more noise →)")
        ax.set_title("Words recognised and timed within 50 ms (F1@50ms) as noise rises, TIMIT",
                     loc="left", color=t["ink"], fontsize=11, fontweight="bold", pad=12)
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)


def top_rows(aligner: bool, n: int = 5) -> List[Dict]:
    """Best configuration per system of one type on Buckeye, ranked by Acc@50ms."""
    out, seen = [], set()
    for r in sorted(clean_rows("buckeye"), key=lambda r: -r["acc"]["50ms"]):
        if r["aligner"] != aligner or family(r["name"]) in seen or r["name"] in NOT_IN_HEADLINE:
            continue
        seen.add(family(r["name"]))
        out.append(r)
        if len(out) == n:
            break
    return out


def top_table(aligner: bool, n: int = 5) -> str:
    """Headline table: the systems of top_rows with Buckeye MAE, Acc@50ms and speed."""
    out = ["| | System | Deployment | Word recall | MAE (ms) | Acc@50ms | Speed (× real time) |",
           "| ---: | --- | --- | ---: | ---: | ---: | ---: |"]
    for i, r in enumerate(top_rows(aligner, n), 1):
        out.append(f"| {i} | {label(r['name'])} | {kind(r)} | {pct(r['recall'])} "
                   f"| {r['mae']:.1f} | {pct(r['acc']['50ms'])} | {fmt_speed(r['rtf'])} |")
    return "\n".join(out)


def readme_tables(noise: Dict[str, Dict]) -> Dict[str, str]:
    """README tables by marker id; every table exists once per system type."""
    aligners = {r["name"] for r in clean_rows("timit") if r["aligner"]}
    tables = {}
    for aligner, tag, _ in TYPES:
        names = {n for n in noise if (n in aligners) == aligner}
        tables[f"top-{tag}"] = top_table(aligner)
        for ds, _ in DATASETS[:2]:
            tables[f"{ds}-{tag}"] = readme_acc_table(clean_rows(ds), aligner)
        tables[f"noise-f1-50-{tag}"] = noise_table(noise, "f1", names)
        tables[f"noise-f1-100-{tag}"] = noise_table(noise, "f1_100", names)
    return tables


def write_readme(tables: Dict[str, str]) -> None:
    """Replace every ``<!-- table:ID -->`` ... ``<!-- /table -->`` block of the README."""
    path = os.path.join(ROOT, "README.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for key, table in tables.items():
        pattern = re.compile(rf"(<!-- table:{re.escape(key)} -->\n).*?(<!-- /table -->)", re.S)
        if not pattern.search(text):
            raise SystemExit(f"README.md has no marker for table '{key}'")
        text = pattern.sub(lambda m: m.group(1) + table + "\n" + m.group(2), text)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--headline", action="store_true", help="Update the README tables in place (between the table markers) and print them.")
    args = ap.parse_args()
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)

    noise = noise_rows()
    headline_rows = [r for r in clean_rows("buckeye") if r["name"] not in NOT_IN_HEADLINE]
    speed_plot(headline_rows, os.path.join(ROOT, "docs", "speed_vs_mae_buckeye.png"))
    img = os.path.join(ROOT, "docs", "img")
    os.makedirs(img, exist_ok=True)
    for theme in THEMES:
        accuracy_speed_plot(headline_rows, os.path.join(img, f"accuracy_vs_speed_{theme}.png"), theme)
        noise_plot(noise, os.path.join(img, f"noise_robustness_{theme}.png"), theme)
    # 1280 x 640 image for the repository's social preview (Settings > Social preview).
    accuracy_speed_plot(headline_rows, os.path.join(img, "social_preview.png"), "light",
                        figsize=(9.6, 4.8), dpi=1280 / 9.6,
                        title="Nyra Speech Timing Benchmark: word timing accuracy against speed")

    parts = ["# Full results\n",
             "Generated by `scripts/build_report.py`. See the README for metric definitions.\n"]
    for ds, title in DATASETS:
        rows = clean_rows(ds)
        parts += [f"## {title}\n", "### Timing accuracy (matched words)\n", acc_table(rows, False),
                  "### F1 (recognition and timing combined)\n", f1_table(rows), ""]
    parts += ["## Noise robustness (TIMIT + Gaussian noise)\n",
              "### F1@50ms\n", noise_table(noise, "f1"), "",
              "### F1@100ms\n", noise_table(noise, "f1_100"), "",
              "### Acc@50ms (matched words only)\n", noise_table(noise, "acc"), "",
              "### Word recall\n", noise_table(noise, "recall"), ""]
    with open(os.path.join(ROOT, "docs", "RESULTS.md"), "w") as f:
        f.write("\n".join(parts))

    if args.headline:
        tables = readme_tables(noise)
        write_readme(tables)
        for key, table in tables.items():
            print(f"### {key}\n\n{table}\n")


if __name__ == "__main__":
    main()
