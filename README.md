<h1 align="center">🎙️ Nyra Speech Timing Benchmark</h1>

<p align="center">
  <b>How precisely do speech systems place word boundaries?</b><br>
  31 forced aligners, ASR models and hosted speech APIs, scored against hand-labelled word times.
</p>

<p align="center">
  <a href="https://github.com/nyrahealth/nyra_speech_timing_benchmark/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/nyrahealth/nyra_speech_timing_benchmark?style=flat&logo=github&label=stars&color=2f46ff"></a>
  <img alt="31 systems" src="https://img.shields.io/badge/systems-31-2f46ff">
  <img alt="Test sets" src="https://img.shields.io/badge/test%20sets-Buckeye%20%C2%B7%20FluencyBank%20%C2%B7%20TIMIT-0a1650">
  <a href="https://github.com/nyrahealth/nyra_speech_timing_benchmark/commits/main"><img alt="Last update" src="https://img.shields.io/github/last-commit/nyrahealth/nyra_speech_timing_benchmark?label=updated&color=0a1650"></a>
  <a href="#-add-your-system"><img alt="New systems welcome" src="https://img.shields.io/badge/new%20systems-welcome-1baf7a"></a>
</p>

<p align="center">
  <a href="#-leaderboard">🏆 Leaderboard</a> ·
  <a href="#-noise-robustness">🔊 Noise</a> ·
  <a href="#-how-to-read-the-numbers">📖 Reading the numbers</a> ·
  <a href="#-add-your-system">📤 Add your system</a> ·
  <a href="#-quick-start">💻 Quick start</a> ·
  <a href="#-citation">📝 Cite</a>
</p>

> **Most hosted speech APIs time fewer than half of the words to within 50 ms. The best forced aligners reach 90%.**
> Word timestamps drive subtitles, audio editing, dubbing and speech therapy tools, yet they are
> rarely measured. This benchmark measures them on conversational speech (Buckeye), stuttered
> speech (FluencyBank) and read speech under noise (TIMIT), and also how fast each system runs.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/accuracy_vs_speed_dark.png">
    <img src="docs/img/accuracy_vs_speed_light.png" alt="Share of words timed within 50 ms against processing speed for every system on Buckeye" width="860">
  </picture>
</p>

### Top systems

The five best forced aligners and the five best ASR systems on Buckeye (best configuration of
each); the chart above shows all of them. **MAE** is the mean absolute error of word start and
end times, **Acc@50ms** the share of words whose start and end are both within 50 ms of the
hand-labelled reference.

**Why two rankings.** A forced aligner is given the transcript and only has to place the words
in time. An ASR system has to recognise the words first and is timed on the words it got right
(**word recall**). The two solve different tasks, so each has its own table.

**Why Buckeye decides the ranking.** Buckeye is spontaneous conversational speech with
hand-labelled word boundaries. Of the three test sets it is, in our opinion, the closest to the
audio these systems meet in real use, so it sets the order of the leaderboard.

**🎯 Forced aligners** (transcript given)

<!-- table:top-fa -->
| | System | Deployment | Word recall | MAE (ms) | Acc@50ms | Speed (× real time) |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | `nyra_fa` (nyra labs) | local | 100.0 | 18.4 | 90.7 | 600× |
| 2 | `fusealign` (Zyphra) | local | 100.0 | 18.8 | 89.2 | 752× |
| 3 | `cohere_transcribe_2_fa` (Cohere) | local | 100.0 | 20.2 | 88.0 | 140× |
| 4 | `olign_v1.2.2` (Olewave) | hosted API | 99.9 | 22.2 | 87.9 | 5.0× |
| 5 | `cohere_transcribe_2_nano_fa` (Cohere) | local | 100.0 | 20.9 | 87.3 | 209× |
<!-- /table -->

**🗣️ ASR systems** (transcribe and time)

<!-- table:top-asr -->
| | System | Deployment | Word recall | MAE (ms) | Acc@50ms | Speed (× real time) |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | `cohere_transcribe_2_asr` (Cohere) | local | 93.4 | 17.1 | 89.5 | 9.7× |
| 2 | `cohere_transcribe_2_nano_asr` (Cohere) | local | 93.2 | 17.1 | 89.3 | 16× |
| 3 | `mai_transcribe_2.5` (Microsoft) | hosted API | 91.8 | 22.7 | 82.4 | 15× |
| 4 | `fish_transcribe_1_pro` (Fish Audio) | hosted API | 93.2 | 35.5 | 75.8 | 21× |
| 5 | `crisperwhisper_2.0_large` (nyra labs) | local | 93.2 | 38.8 | 66.1 | 35× |
<!-- /table -->

All 30 rows, more metrics and the second test set are in the [leaderboard](#-leaderboard) below.

<p align="center">
  ⭐ <b><a href="https://github.com/nyrahealth/nyra_speech_timing_benchmark">Star the repository</a> to follow new systems as we add them.</b>
</p>

## 🆕 Latest additions

| Date | What changed |
| --- | --- |
| 18 Dec 2026 | FuseAlign re-evaluated with its v2 checkpoint (`fusealign-multilingual-v2`): 89.2 Acc@50ms on Buckeye (83.2 with `ns4-step60000`), 87.2 on TIMIT (80.6), 79.9 on FluencyBank (82.2). |
| 7 Dec 2026 | `granite_speech_4.1_2b_plus` (IBM Granite Speech 4.1 2B Plus) added on all three test sets: 80.0 Acc@50ms on TIMIT, 27.7 on Buckeye, where its word times drift on clips longer than a few seconds. |
| 7 Dec 2026 | Leaderboard split into forced aligners and ASR systems. Cohere Transcribe 2.0 and 2.0 Nano added, each as forced aligner (88.0 and 87.3 Acc@50ms on Buckeye) and as ASR system (89.5 and 89.3, the best ASR systems so far). |
| 4 Dec 2026 | `mai_transcribe_2.5` (Microsoft MAI-Transcribe-2.5 via OpenRouter) added on all three test sets: 82.4 Acc@50ms on Buckeye, the best ASR system so far. |
| 1 Dec 2026 | `nyra_fa` re-evaluated with `nyra-forced-aligner` 0.3.0. Olign re-evaluated with service version 1.2.2; words it reports as not spoken now count as missed. F1@100ms noise table. Dutch (`ifa_nl`) and French (`rhapsodie_fr`) test sets with their preparation scripts. |
| 19 Nov 2026 | FuseAlign re-evaluated with the `ns4-step60000` checkpoint, now also on FluencyBank. MFA `english_us_arpa` rows added. |
| 11 Nov 2026 | FuseAlign (Zyphra) added. |
| 2 Nov 2026 | First public release. |

Missing a system? [Request it](https://github.com/nyrahealth/nyra_speech_timing_benchmark/issues/new?template=benchmark-request.yml)
or [add it yourself](#-add-your-system).

## 🏆 Leaderboard

Per-word timing on the full test sets, in two tables per test set: **forced aligners**, which
are given the transcript, and **ASR systems**, which are timed on the words they recognised, so
read their accuracy together with **word recall**. Each table is sorted by Acc@50ms. Buckeye
comes first and is open by default because it sets the ranking (see
[Top systems](#top-systems)). **Speed** is how many times faster than real time a system
processes one clip. Column definitions are in
[How to read the numbers](#-how-to-read-the-numbers); TIMIT, F1 and medians are in
[`docs/RESULTS.md`](docs/RESULTS.md).

<details open>
<summary><b>💬 Buckeye: conversational speech, 2,008 clips, 80,507 words</b></summary>

`mwa_buckeye` was trained on Buckeye recordings (in-domain).

**🎯 Forced aligners**

<!-- table:buckeye-fa -->
| System | Deployment | Word recall | MAE (ms) | mIoU | Acc@25ms | Acc@50ms | Acc@100ms | Acc@200ms | Speed (× real time) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `nyra_fa` (nyra labs) | local | 100.0 | 18.4 | 83.4 | 65.7 | 90.7 | 97.9 | 99.4 | 600× |
| `fusealign` (Zyphra) | local | 100.0 | 18.8 | 83.2 | 64.0 | 89.2 | 98.0 | 99.3 | 752× |
| `cohere_transcribe_2_fa` (Cohere) | local | 100.0 | 20.2 | 83.1 | 65.7 | 88.0 | 96.6 | 99.0 | 140× |
| `olign_v1.2.2` (Olewave) | hosted API | 99.9 | 22.2 | 85.7 | 69.9 | 87.9 | 95.4 | 98.0 | 5.0× |
| `cohere_transcribe_2_nano_fa` (Cohere) | local | 100.0 | 20.9 | 82.9 | 65.0 | 87.3 | 96.3 | 98.8 | 209× |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, wide beam) | local | 99.9 | 25.3 | 82.6 | 61.4 | 86.8 | 95.7 | 98.3 | 0.4× |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, default beam) | local | 99.4 | 49.2 | 81.0 | 60.1 | 84.9 | 93.8 | 96.5 | 0.3× |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, wide beam) | local | 99.9 | 35.7 | 79.0 | 53.0 | 79.1 | 92.1 | 96.8 | 0.8× |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, default beam) | local | 98.7 | 48.9 | 78.2 | 52.5 | 78.3 | 91.2 | 95.9 | 0.9× |
| `qwen_fa` (Qwen) | local | 99.9 | 39.4 | 71.1 | 28.7 | 75.0 | 94.4 | 97.9 | 359× |
| `mwa_buckeye` (MLSpeech) | local | 100.0 | 108.7 | 64.6 | 38.9 | 58.9 | 73.2 | 80.7 | 0.8× |
| `mwa_timit` (MLSpeech) | local | 100.0 | 143.2 | 58.9 | 31.7 | 51.3 | 66.4 | 75.8 | 0.8× |
| `mms_fa` (Meta) | local | 100.0 | 52.7 | 62.1 | 15.2 | 49.9 | 86.5 | 96.8 | 362× |
| `ctc_segmentation` | local | 100.0 | 81.0 | 63.5 | 18.3 | 48.8 | 75.0 | 85.9 | 582× |
| Cue (ElevenLabs) | hosted API | 100.0 | 50.8 | 58.4 | 7.5 | 32.4 | 81.4 | 98.3 | 106× |
| `nemo_fa` (NVIDIA) | local | 100.0 | 72.6 | 44.3 | 5.5 | 20.4 | 58.8 | 94.8 | 91× |
<!-- /table -->

**🗣️ ASR systems**

<!-- table:buckeye-asr -->
| System | Deployment | Word recall | MAE (ms) | mIoU | Acc@25ms | Acc@50ms | Acc@100ms | Acc@200ms | Speed (× real time) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cohere_transcribe_2_asr` (Cohere) | local | 93.4 | 17.1 | 84.1 | 66.9 | 89.5 | 97.8 | 99.5 | 9.7× |
| `cohere_transcribe_2_nano_asr` (Cohere) | local | 93.2 | 17.1 | 84.2 | 66.7 | 89.3 | 97.9 | 99.6 | 16× |
| `mai_transcribe_2.5` (Microsoft) | hosted API | 91.8 | 22.7 | 80.5 | 53.1 | 82.4 | 95.4 | 98.8 | 15× |
| `fish_transcribe_1_pro` (Fish Audio) | hosted API | 93.2 | 35.5 | 71.9 | 28.9 | 75.8 | 94.9 | 98.4 | 21× |
| `crisperwhisper_2.0_large` (nyra labs) | local | 93.2 | 38.8 | 71.7 | 32.7 | 66.1 | 87.4 | 96.7 | 35× |
| `xai_grok_stt` (xAI) | hosted API | 92.9 | 48.8 | 62.8 | 15.3 | 50.5 | 87.8 | 97.5 | 36× |
| `cartesia_ink_whisper` (Cartesia) | hosted API | 88.6 | 144.8 | 57.4 | 12.7 | 35.3 | 63.9 | 80.5 | 73× |
| `nemotron_transcribe` (NVIDIA) | local | 93.8 | 60.1 | 60.4 | 10.5 | 33.4 | 72.5 | 93.5 | 20× |
| `mai_transcribe_2` (Microsoft) | hosted API | 91.7 | 54.4 | 56.0 | 8.9 | 31.0 | 73.2 | 98.1 | 22× |
| `assemblyai_u35_pro` (AssemblyAI) | hosted API | 88.7 | 68.1 | 53.6 | 8.9 | 30.9 | 74.6 | 95.8 | 4.4× |
| `gemini_transcribe_1` (Google) | hosted API | 90.8 | 87.3 | 57.7 | 8.8 | 30.6 | 70.5 | 88.8 | 28× |
| `granite_speech_4.1_2b_plus` (IBM) | local | 91.9 | 283.5 | 36.9 | 14.9 | 27.7 | 41.6 | 61.8 | 1.0× |
| `deepgram_nova3` (Deepgram) | hosted API | 92.7 | 87.6 | 49.5 | 3.8 | 14.8 | 50.9 | 89.5 | 65× |
| `canary` (NVIDIA) | local | 88.2 | 107.2 | 30.4 | 2.7 | 10.0 | 33.6 | 79.6 | 18× |
| `whisperx` | local | 88.1 | 89.8 | 42.0 | 1.0 | 8.7 | 54.0 | 93.7 | 30× |
<!-- /table -->

</details>

<details>
<summary><b>🔁 FluencyBank: stuttered speech, 300 clips, 5,487 words (click to open)</b></summary>

**🎯 Forced aligners**

<!-- table:fluency_bank_stutter-fa -->
| System | Deployment | Word recall | MAE (ms) | mIoU | Acc@25ms | Acc@50ms | Acc@100ms | Acc@200ms | Speed (× real time) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `fusealign` (Zyphra) | local | 100.0 | 61.0 | 79.9 | 57.2 | 79.9 | 88.4 | 93.1 | 752× |
| `cohere_transcribe_2_nano_fa` (Cohere) | local | 100.0 | 65.8 | 75.4 | 41.6 | 73.5 | 86.7 | 92.2 | 209× |
| `cohere_transcribe_2_fa` (Cohere) | local | 100.0 | 66.0 | 75.2 | 40.0 | 72.9 | 87.1 | 92.7 | 140× |
| `nyra_fa` (nyra labs) | local | 99.9 | 73.7 | 74.3 | 34.4 | 70.4 | 87.3 | 93.2 | 600× |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, wide beam) | local | 100.0 | 121.5 | 67.1 | 28.8 | 58.3 | 76.3 | 85.7 | 0.4× |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, default beam) | local | 91.2 | 189.0 | 66.3 | 28.5 | 57.6 | 75.4 | 84.3 | 0.3× |
| `olign_v1.2.2` (Olewave) | hosted API | 96.1 | 156.5 | 64.9 | 25.8 | 54.2 | 72.6 | 83.0 | 5.0× |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, wide beam) | local | 100.0 | 160.3 | 61.6 | 22.3 | 49.3 | 68.2 | 80.9 | 0.8× |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, default beam) | local | 93.1 | 227.6 | 61.2 | 21.7 | 49.2 | 67.8 | 80.1 | 0.9× |
| `qwen_fa` (Qwen) | local | 100.0 | 109.4 | 60.0 | 14.3 | 44.6 | 73.7 | 85.6 | 359× |
| `mms_fa` (Meta) | local | 100.0 | 154.8 | 53.8 | 12.1 | 37.5 | 65.0 | 82.1 | 362× |
| Cue (ElevenLabs) | hosted API | 100.0 | 100.1 | 57.9 | 9.7 | 33.5 | 70.2 | 89.9 | 106× |
| `mwa_buckeye` (MLSpeech) | local | 100.0 | 304.7 | 43.7 | 8.1 | 28.8 | 47.9 | 60.4 | 0.8× |
| `mwa_timit` (MLSpeech) | local | 100.0 | 367.1 | 40.2 | 8.0 | 26.0 | 41.9 | 55.0 | 0.8× |
| `ctc_segmentation` | local | 100.0 | 208.8 | 50.4 | 7.3 | 25.5 | 48.3 | 66.6 | 582× |
| `nemo_fa` (NVIDIA) | local | 100.0 | 124.2 | 41.7 | 4.9 | 18.1 | 49.0 | 81.4 | 91× |
<!-- /table -->

**🗣️ ASR systems**

<!-- table:fluency_bank_stutter-asr -->
| System | Deployment | Word recall | MAE (ms) | mIoU | Acc@25ms | Acc@50ms | Acc@100ms | Acc@200ms | Speed (× real time) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cohere_transcribe_2_nano_asr` (Cohere) | local | 86.8 | 44.5 | 79.7 | 45.5 | 79.4 | 91.9 | 96.4 | 16× |
| `cohere_transcribe_2_asr` (Cohere) | local | 90.2 | 47.6 | 78.4 | 42.8 | 77.0 | 91.1 | 95.7 | 9.7× |
| `mai_transcribe_2.5` (Microsoft) | hosted API | 88.0 | 57.1 | 75.2 | 33.5 | 66.8 | 84.6 | 93.1 | 15× |
| `fish_transcribe_1_pro` (Fish Audio) | hosted API | 90.3 | 91.8 | 63.3 | 16.6 | 49.2 | 75.8 | 87.9 | 21× |
| `crisperwhisper_2.0_large` (nyra labs) | local | 91.1 | 95.9 | 64.5 | 19.5 | 45.8 | 71.7 | 86.6 | 35× |
| `nemotron_transcribe` (NVIDIA) | local | 86.1 | 95.9 | 61.4 | 9.1 | 32.7 | 64.5 | 82.8 | 20× |
| `gemini_transcribe_1` (Google) | hosted API | 82.2 | 168.0 | 57.8 | 10.5 | 32.6 | 61.0 | 75.2 | 28× |
| `mai_transcribe_2` (Microsoft) | hosted API | 87.4 | 79.1 | 58.5 | 9.6 | 30.5 | 66.5 | 90.9 | 22× |
| `assemblyai_u35_pro` (AssemblyAI) | hosted API | 81.0 | 138.2 | 51.2 | 6.9 | 24.3 | 58.8 | 83.5 | 4.4× |
| `granite_speech_4.1_2b_plus` (IBM) | local | 83.1 | 477.2 | 35.8 | 10.5 | 24.1 | 37.2 | 54.6 | 1.0× |
| `cartesia_ink_whisper` (Cartesia) | hosted API | 76.8 | 578.4 | 44.9 | 4.4 | 18.4 | 41.5 | 60.8 | 73× |
| `whisperx` | local | 74.6 | 171.8 | 44.6 | 2.8 | 9.0 | 47.9 | 80.5 | 30× |
| `canary` (NVIDIA) | local | 77.9 | 135.2 | 31.1 | 2.0 | 8.5 | 29.1 | 72.0 | 18× |
| `deepgram_nova3` (Deepgram) | hosted API | 83.6 | 158.0 | 40.9 | 1.0 | 4.6 | 22.5 | 72.2 | 65× |
| `xai_grok_stt` (xAI) | hosted API | 84.7 | 145.6 | 37.7 | 0.3 | 1.4 | 31.8 | 84.9 | 36× |
<!-- /table -->

</details>

<details>
<summary><b>⚙️ Hardware behind the speed column</b></summary>

All local systems ran on a single NVIDIA L40 GPU except `fusealign`, which was timed on an NVIDIA H100 80GB (on that H100 `mms_fa` runs at 432× real time against 362× on the L40; `results_speed_h100/`). That run used the earlier `cjkft-step2500` checkpoint, which has the same network as the current one (only the weights differ). `mfa` runs on the CPU. For hosted APIs, speed includes uploading the audio and the network round trip.

</details>

## 🔊 Noise robustness

TIMIT test set (1,626 utterances) with white Gaussian noise added, from clean down to 0 dB SNR.

**Why TIMIT for noise.** TIMIT is clean read speech with hand-labelled word boundaries, which
is the easier case for every system. Starting from an easy baseline isolates the effect of the
noise: what a system loses as the SNR drops comes from the noise and not from the difficulty of
the speech.

Under noise many systems stop recognising words, so this view uses **F1**, which counts a word
only if it is both recognised and timed within the collar (missed and hallucinated words count
as errors). The chart shows the six best systems on clean audio.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/noise_robustness_dark.png">
    <img src="docs/img/noise_robustness_light.png" alt="F1 at 50 ms from clean audio down to 0 dB SNR for the six best systems on TIMIT" width="860">
  </picture>
</p>

<details>
<summary><b>F1@50ms, all systems (click to open)</b></summary>

`mwa_timit` was trained on TIMIT (in-domain); TIMIT is also part of the timestamp training data of `granite_speech_4.1_2b_plus`.

**🎯 Forced aligners**

<!-- table:noise-f1-50-fa -->
| System | clean | 30 dB | 20 dB | 10 dB | 5 dB | 0 dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `cohere_transcribe_2_nano_fa` (Cohere) | 88.8 | 88.8 | 88.4 | 86.4 | 83.6 | 78.4 |
| `cohere_transcribe_2_fa` (Cohere) | 88.4 | 88.3 | 87.9 | 85.8 | 82.6 | 76.2 |
| `fusealign` (Zyphra) | 87.2 | 88.4 | 88.5 | 87.9 | 86.9 | 85.2 |
| `nyra_fa` (nyra labs) | 86.5 | 86.5 | 86.7 | 84.5 | 79.0 | 62.6 |
| `olign_v1.2.2` (Olewave) | 86.1 | 86.4 | 84.9 | 79.8 | 66.1 | 32.7 |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, wide beam) | 84.5 | 85.7 | 81.5 | 59.1 | 40.2 | 19.9 |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, default beam) | 84.4 | 85.8 | 81.5 | 58.9 | 39.5 | 17.3 |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, wide beam) | 77.7 | 76.9 | 64.0 | 34.0 | 16.2 | 4.2 |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, default beam) | 77.6 | 76.7 | 63.9 | 33.8 | 14.0 | 2.2 |
| `qwen_fa` (Qwen) | 70.8 | 72.3 | 70.8 | 51.5 | 29.7 | 13.2 |
| `mwa_timit` (MLSpeech) | 53.5 | 51.9 | 49.4 | 45.2 | 39.2 | 26.0 |
| `mms_fa` (Meta) | 51.3 | 51.1 | 50.8 | 50.3 | 49.5 | 46.9 |
| `mwa_buckeye` (MLSpeech) | 49.8 | 47.8 | 44.0 | 39.2 | 33.2 | 22.4 |
| `ctc_segmentation` | 38.9 | 38.5 | 38.3 | 36.3 | 31.8 | 19.9 |
| Cue (ElevenLabs) | 32.5 | 31.8 | 31.7 | 32.7 | 33.8 | 35.3 |
| `nemo_fa` (NVIDIA) | 19.3 | 19.3 | 20.1 | 22.2 | 23.9 | 25.7 |
<!-- /table -->

**🗣️ ASR systems**

<!-- table:noise-f1-50-asr -->
| System | clean | 30 dB | 20 dB | 10 dB | 5 dB | 0 dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `cohere_transcribe_2_asr` (Cohere) | 87.5 | 87.3 | 86.9 | 84.6 | 81.1 | 72.8 |
| `cohere_transcribe_2_nano_asr` (Cohere) | 87.3 | 87.3 | 86.8 | 84.5 | 80.7 | 72.3 |
| `mai_transcribe_2.5` (Microsoft) | 81.9 | 82.5 | 82.7 | 82.1 | 80.7 | 76.4 |
| `granite_speech_4.1_2b_plus` (IBM) | 78.2 | 81.1 | 82.9 | 81.4 | 77.4 | 67.8 |
| `fish_transcribe_1_pro` (Fish Audio) | 69.5 | 71.2 | 70.3 | 53.6 | 30.7 | 12.1 |
| `crisperwhisper_2.0_large` (nyra labs) | 69.3 | 69.1 | 66.2 | 58.8 | 46.4 | 13.6 |
| `xai_grok_stt` (xAI) | 50.4 | 50.2 | 49.7 | 48.7 | 46.2 | 38.3 |
| `assemblyai_u35_pro` (AssemblyAI) | 33.0 | 32.9 | 31.2 | 25.2 | 15.6 | 4.1 |
| `mai_transcribe_2` (Microsoft) | 27.4 | 27.4 | 27.3 | 27.4 | 27.4 | 27.3 |
| `assemblyai_u2_disfl` (AssemblyAI) | 26.8 | 26.4 | 26.1 | 25.2 | 25.4 | 24.9 |
| `gemini_transcribe_1` (Google) | 24.2 | 24.6 | 24.0 | 22.8 | 21.9 | 18.9 |
| `nemotron_transcribe` (NVIDIA) | 23.1 | 25.6 | 25.1 | 23.3 | 22.1 | 18.8 |
| `cartesia_ink_whisper` (Cartesia) | 20.3 | 20.7 | 20.8 | 21.0 | 21.0 | 19.2 |
| `deepgram_nova3` (Deepgram) | 20.2 | 20.4 | 20.1 | 19.8 | 18.9 | 14.9 |
| `whisperx` | 13.3 | 12.2 | 11.1 | 8.9 | 6.1 | 1.6 |
| `canary` (NVIDIA) | 12.9 | 12.7 | 12.5 | 12.4 | 12.3 | 11.5 |
<!-- /table -->

</details>

<details>
<summary><b>F1@100ms, all systems (click to open)</b></summary>

**🎯 Forced aligners**

<!-- table:noise-f1-100-fa -->
| System | clean | 30 dB | 20 dB | 10 dB | 5 dB | 0 dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `cohere_transcribe_2_nano_fa` (Cohere) | 97.9 | 97.8 | 97.7 | 97.0 | 95.9 | 93.2 |
| `cohere_transcribe_2_fa` (Cohere) | 97.9 | 97.8 | 97.6 | 96.8 | 95.6 | 92.3 |
| `fusealign` (Zyphra) | 97.8 | 98.2 | 98.4 | 98.5 | 98.2 | 97.7 |
| `nyra_fa` (nyra labs) | 97.9 | 97.9 | 97.8 | 96.6 | 93.5 | 83.2 |
| `olign_v1.2.2` (Olewave) | 96.9 | 96.8 | 96.7 | 94.3 | 84.9 | 51.6 |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, wide beam) | 96.9 | 96.7 | 93.7 | 80.8 | 63.7 | 37.9 |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, default beam) | 96.8 | 96.7 | 93.7 | 80.6 | 61.9 | 31.6 |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, wide beam) | 94.6 | 92.6 | 83.2 | 58.8 | 34.3 | 12.2 |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, default beam) | 94.5 | 92.4 | 82.9 | 58.2 | 28.4 | 5.8 |
| `qwen_fa` (Qwen) | 95.0 | 95.3 | 94.2 | 82.5 | 60.7 | 34.6 |
| `mwa_timit` (MLSpeech) | 75.3 | 74.5 | 74.1 | 72.1 | 66.4 | 47.1 |
| `mms_fa` (Meta) | 93.2 | 93.1 | 93.0 | 92.1 | 90.8 | 86.6 |
| `mwa_buckeye` (MLSpeech) | 73.0 | 71.6 | 70.0 | 65.8 | 57.6 | 41.9 |
| `ctc_segmentation` | 82.6 | 82.3 | 82.3 | 80.4 | 74.6 | 52.0 |
| Cue (ElevenLabs) | 83.3 | 82.8 | 82.6 | 82.6 | 82.6 | 80.9 |
| `nemo_fa` (NVIDIA) | 66.4 | 66.5 | 67.3 | 69.3 | 70.7 | 71.2 |
<!-- /table -->

**🗣️ ASR systems**

<!-- table:noise-f1-100-asr -->
| System | clean | 30 dB | 20 dB | 10 dB | 5 dB | 0 dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `cohere_transcribe_2_asr` (Cohere) | 96.9 | 96.7 | 96.5 | 95.3 | 93.6 | 87.4 |
| `cohere_transcribe_2_nano_asr` (Cohere) | 96.1 | 96.1 | 95.8 | 94.6 | 92.1 | 84.5 |
| `mai_transcribe_2.5` (Microsoft) | 96.3 | 96.4 | 96.5 | 96.0 | 95.6 | 91.9 |
| `granite_speech_4.1_2b_plus` (IBM) | 94.8 | 95.0 | 94.8 | 93.5 | 90.7 | 82.9 |
| `fish_transcribe_1_pro` (Fish Audio) | 93.7 | 94.0 | 93.1 | 82.2 | 60.5 | 32.5 |
| `crisperwhisper_2.0_large` (nyra labs) | 90.2 | 89.9 | 86.2 | 79.6 | 65.4 | 22.2 |
| `xai_grok_stt` (xAI) | 91.6 | 91.3 | 91.1 | 89.0 | 84.8 | 71.0 |
| `assemblyai_u35_pro` (AssemblyAI) | 78.3 | 78.7 | 76.2 | 61.5 | 40.7 | 15.5 |
| `mai_transcribe_2` (Microsoft) | 65.6 | 65.7 | 65.8 | 65.9 | 65.9 | 65.0 |
| `assemblyai_u2_disfl` (AssemblyAI) | 75.4 | 74.5 | 74.0 | 73.3 | 71.5 | 66.2 |
| `gemini_transcribe_1` (Google) | 72.3 | 72.1 | 71.5 | 70.3 | 68.0 | 57.3 |
| `nemotron_transcribe` (NVIDIA) | 67.8 | 69.2 | 68.6 | 65.5 | 61.6 | 52.4 |
| `cartesia_ink_whisper` (Cartesia) | 57.8 | 58.0 | 57.6 | 56.7 | 55.6 | 49.7 |
| `deepgram_nova3` (Deepgram) | 59.7 | 60.0 | 59.9 | 59.0 | 56.5 | 45.7 |
| `whisperx` | 59.5 | 56.7 | 54.3 | 49.2 | 40.0 | 14.1 |
| `canary` (NVIDIA) | 41.1 | 41.1 | 41.0 | 40.7 | 40.3 | 36.7 |
<!-- /table -->

</details>

Acc@50ms and word recall per SNR are in
[`docs/RESULTS.md`](docs/RESULTS.md#noise-robustness-timit--gaussian-noise).

## 📖 How to read the numbers

- **Acc@25/50/100/200ms**: timing accuracy of matched words; the headline
  metric. 25 ms is the precision ceiling (roughly the length of a phone),
  200 ms is "roughly right".
- **Word recall**: matched reference words / all reference words. ~100% for
  forced aligners. For ASR systems it is the share of words their
  timing numbers cover; low recall means the accuracy columns describe an easier
  subset.
- **MAE**: mean per-word error \((|\Delta_\text{start}|+|\Delta_\text{end}|)/2\),
  i.e. onset and offset error averaged. Some papers (e.g. McAuliffe et al.
  2026) and benchmarks report the onset error only, so their numbers are not
  directly comparable; onset-only (`mae_ms.start`) and offset-only
  (`mae_ms.end`) errors are stored in every result JSON.
  It is heavy-tailed: a few failed utterances dominate it (e.g. `mfa` on
  FluencyBank: 228 ms mean, 35 ms median). Medians are in `docs/RESULTS.md`.
- **mIoU**: mean overlap (intersection over union) of predicted and reference
  word intervals.
- **Speed**: audio duration / wall-clock processing time (the inverse of the
  real-time factor; 100× means 1 s of processing per 100 s of audio). Measured
  one clip at a time (no batching, no concurrency) on the 100 longest Buckeye
  clips (20 s each, 33 min of audio), after loading the model and two untimed
  warm-up clips. Local systems ran sequentially on one NVIDIA L40 GPU with
  nothing else on it (`fusealign`: one NVIDIA H100, see above) (`mfa` runs on the CPU); `crisperwhisper_2.0_large` is timed with its CTranslate2
  backend. For hosted APIs it is the end-to-end request time (uploading the
  audio, queueing, processing, returning the response), i.e. what a caller
  waits. Requests were sent from a cloud VM in Montréal with a very fast
  connection (Ookla speed test against a Montréal server: ~7.8 Gbit/s down,
  ~17 Gbit/s up, 0.7 ms ping). The time still includes network transfer and
  depends on the route to the provider and its load at the time, so read it as
  the latency a client sees, not as the speed of the model itself. Raw timings are in
  `results_speed/`; reproduce with
  `nyra-timing speed --dataset buckeye --model <name> --longest 100 --out results_speed`.
- **F1@X** (in `docs/RESULTS.md`): recognition and timing combined. Precision =
  hits / predicted words, recall = hits / reference words.

Exact definitions are in [Metric definitions](#-metric-definitions).

## 🧪 Systems evaluated

<details>
<summary><b>All 31 systems with model and API versions (click to open)</b></summary>

| System | Type | Model / API | Deployment |
| --- | --- | --- | --- |
| `nyra_fa` (nyra labs) | forced aligner | `nyralabs/nyra_forced_aligner_multilingual` (English), `nyra-forced-aligner` 0.3.0 | local |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, default beam) | forced aligner | Montreal Forced Aligner 3.3.9, pretrained `english_mfa` 3.1.0 acoustic model and dictionary, default beam 10 / retry beam 40 (`--model mfa`) | local (CPU) |
| `mfa` (MFA 3.3.9, `english_mfa` 3.1.0, wide beam) | forced aligner | same model, beam 400 / retry beam 4000, so almost no utterance is dropped (`--model mfa_widebeam`) | local (CPU) |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, default beam) | forced aligner | Montreal Forced Aligner 3.3.9, pretrained `english_us_arpa` 3.0.0 acoustic model and dictionary (ARPAbet), default beam 10 / retry beam 40 (`--model mfa_arpa`) | local (CPU) |
| `mfa` (MFA 3.3.9, `english_us_arpa` 3.0.0, wide beam) | forced aligner | same model, beam 400 / retry beam 4000 (`--model mfa_arpa_widebeam`) | local (CPU) |
| `qwen_fa` (Qwen) | forced aligner | `Qwen/Qwen3-ForcedAligner-0.6B` | local |
| `fusealign` (Zyphra) | forced aligner | [FuseAlign](https://github.com/Zyphra/fusealign-multilingual) (`fusealign_hub` at `3f11097`), checkpoint `Zyphra/zyphra-fusealign-v2` `fusealign-multilingual-v2` (multilingual noisy student fine-tuned on Dutch), bf16 on CUDA | local |
| `ctc_segmentation` | forced aligner | `wav2vec2-base-960h` + CTC segmentation | local |
| `nemo_fa` (NVIDIA) | forced aligner | NeMo `stt_en_conformer_ctc_large` + Viterbi | local |
| `mms_fa` (Meta) | forced aligner | torchaudio `MMS_FA` (wav2vec2 trained on MMS data) + CTC Viterbi | local |
| `mwa_buckeye` (MLSpeech) | forced aligner | [Multilingual-Word-Aligner](https://github.com/MLSpeech/Multilingual-Word-Aligner) (Interspeech 2026, CC BY-NC), `buckeye` model, trained on Buckeye (in-domain for Buckeye) | local |
| `mwa_timit` (MLSpeech) | forced aligner | same aligner, `timit` model, trained on TIMIT (in-domain for TIMIT) | local |
| `cohere_transcribe_2_fa` (Cohere) | forced aligner | Cohere Transcribe 2.0 (pre-release checkpoint), aligning the reference transcript | local |
| `cohere_transcribe_2_nano_fa` (Cohere) | forced aligner | Cohere Transcribe 2.0 Nano (pre-release checkpoint), aligning the reference transcript | local |
| Cue (ElevenLabs) | forced aligner | ElevenLabs `POST /v1/forced-alignment` (`--model elevenlabs_fa`) | hosted API |
| `olign_v1.3.1` (Olewave) | forced aligner | [Olign](https://github.com/olewave/olign-client) v1 API, service version 1.3.1 (`--model olign_v1`) | hosted API |
| `crisperwhisper_2.0_large` (nyra labs) | ASR system | `nyralabs/CrisperWhisper2.0_large` | local |
| `whisperx` | ASR system | WhisperX, `large-v3-turbo` + wav2vec2 alignment | local |
| `canary` (NVIDIA) | ASR system | `nvidia/canary-1b-v2` | local |
| `cohere_transcribe_2_asr` (Cohere) | ASR system | Cohere Transcribe 2.0 (pre-release checkpoint) | local |
| `cohere_transcribe_2_nano_asr` (Cohere) | ASR system | Cohere Transcribe 2.0 Nano (pre-release checkpoint) | local |
| `granite_speech_4.1_2b_plus` (IBM) | ASR system | `ibm-granite/granite-speech-4.1-2b-plus` in transformers, timestamp prompt, greedy decoding, `repetition_penalty=1.0`; TIMIT is part of its timestamp training data | local |
| `nemotron_transcribe` (NVIDIA) | ASR system | `nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B-FP8` in vLLM, NVIDIA's verbatim prompt, word times from its CTC timestamp head | local |
| `fish_transcribe_1_pro` (Fish Audio) | ASR system | Fish Audio `transcribe-1-pro` | hosted API |
| `xai_grok_stt` (xAI) | ASR system | xAI Grok STT | hosted API |
| `mai_transcribe_2` (Microsoft) | ASR system | `microsoft/mai-transcribe-2` (OpenRouter, verbatim) | hosted API |
| `mai_transcribe_2.5` (Microsoft) | ASR system | `microsoft/mai-transcribe-2.5` (OpenRouter, verbatim) | hosted API |
| `assemblyai_u35_pro` (AssemblyAI) | ASR system | AssemblyAI `universal-3-5-pro` + verbatim prompt | hosted API |
| `assemblyai_u2_disfl` (AssemblyAI) | ASR system | AssemblyAI `universal-2`, `disfluencies=true` | hosted API |
| `cartesia_ink_whisper` (Cartesia) | ASR system | Cartesia `ink-whisper`, batch `/stt` (returns back-to-back words: no pauses, first word from the start of the clip) | hosted API |
| `deepgram_nova3` (Deepgram) | ASR system | Deepgram `nova-3` | hosted API |
| `gemini_transcribe_1` (Google) | ASR system | Google `gemini-transcribe-1` (Gemini API), default verbatim mode, force-aligned word timestamps (returns back-to-back words: no pauses) | hosted API |

</details>

## 📚 Datasets

| Dataset | Split | Clips | Scored words | Content |
| --- | --- | ---: | ---: | --- |
| `buckeye` | test | 2,008 | 80,507 | conversational interviews, non-overlapping ≤20 s chunks of the parent recordings |
| `fluency_bank_stutter` | test | 300 | 5,487 | speech of people who stutter (repetitions, blocks, prolongations) |
| `timit` | test | 1,626 | 14,043 | read sentences, including the 336 `SA` dialect sentences |

The corpora are licensed and **cannot be redistributed**, so this repository
ships code, text-free manifests, every system's predictions and the scored
results. External systems take part by
[contributing an adapter](#-submitting-to-the-leaderboard).

## 📤 Add your system

**Built an aligner or a speech API with word timestamps? Put it on the leaderboard.**
[Open a request](https://github.com/nyrahealth/nyra_speech_timing_benchmark/issues/new?template=benchmark-request.yml) and we will
look into it, or contribute the adapter yourself as described here.

The corpora cannot be redistributed, so we run every system ourselves on the
private ground truth. To get your system on the leaderboard, **contribute an
adapter**: a small Python class that turns one audio clip into word timings.
We then run it on all datasets, the noise sweep and the speed test, score it
and add the row.

1. **Write the adapter.** Subclass
   `nyra_timing_benchmark.models.base.TimingModel` and implement

   ```python
   def predict(self, audio_path, transcript=None, words=None) -> list[tuple[str, float, float]]:
       ...  # [(word, start_s, end_s), ...]
   ```

   - Return every word your system outputs (fillers too), in temporal order,
     with times in **seconds** relative to the start of `audio_path` (16 kHz
     mono wav; Buckeye clips are already cut to the chunk).
   - **Forced aligners** set `requires_transcript = True` and align the
     reference `words` they are given. **ASR systems** ignore `words` and
     return their own recognised words; scoring text-aligns them to the
     reference and only times exact (normalized) matches.
   - Import heavy dependencies inside the adapter so other models keep working
     without them. If your system is much faster in bulk, also override
     `predict_many(items) -> {key: [(word, start, end)]}` (the default loops
     `predict`); the speed test always calls `predict` one clip at a time.
   - **Hosted APIs** read their key from an environment variable and should
     retry transient errors; see the adapters in `nyra_timing_benchmark/models/`.

2. **Register it** in `nyra_timing_benchmark/models/registry.py`: add a factory
   to `MODEL_FACTORIES`, its type to `MODEL_IS_FORCED_ALIGNER` and, for hosted
   APIs, its name to `HOSTED_MODELS`. It then works with `run`, `robustness`
   and `speed` like every built-in system.

3. **Check it** on any audio you have, e.g.
   `python -c "from nyra_timing_benchmark.models.registry import build_model; print(build_model('my_system').predict('clip.wav'))"`.
   If you have a copy of a corpus:
   `nyra-timing run --dataset timit --model my_system --num-samples 20 --out results/ --save-predictions predictions/`.

4. **Open a pull request** with the adapter, its dependencies (an optional
   extra in `pyproject.toml`), the model or API it uses, and a contact. For
   hosted APIs, tell us how to obtain a key; we do not need yours.

We then run `nyra-timing run`, `robustness` and `speed` with your adapter,
which writes predictions in the format below and scores them with
`nyra-timing score`. Published results contain aggregate metrics only, no
ground truth. Systems must not be trained or tuned on the test splits.

### Predictions format (v1.0)

This is what `--save-predictions` writes and `nyra-timing score` reads:

```json
{
  "schema_version": "1.0",
  "model": "my_system",
  "dataset": "timit",
  "condition": {"noise": "clean"},
  "metadata": {"system_type": "forced_aligner", "deployment": "local"},
  "predictions": {
    "<sample_key>": [
      {"word": "hello", "start": 0.15, "end": 0.52},
      {"word": "world", "start": 0.55, "end": 1.02}
    ]
  }
}
```

Samples missing from `predictions` are scored as empty (lower word recall).
`nyra-timing validate --predictions <file> --manifest manifests/<dataset>.json`
checks a file without ground truth (unknown keys, negative or non-finite times,
`end < start`, times past the end of the audio). See
[`examples/predictions_example.json`](examples/predictions_example.json).

## 💻 Quick start

```bash
pip install -e .
pip install -e ".[noise]"      # noise rendering / robustness runs
```

This installs the `nyra-timing` CLI. `numpy` is the only dependency of the scorer. The built-in
adapters, their optional dependencies, environment notes and the hosted API keys are described in
[`docs/SETUP.md`](docs/SETUP.md).

```bash
# Score predictions you already have (dataset is read from the file)
nyra-timing score --predictions my_preds.json --out results/

# Run a built-in adapter
nyra-timing run --dataset timit --model mfa --num-samples 50 --out results/ --save-predictions predictions/

# Compare result files
nyra-timing compare results_full/*.json results_api/*.json
```

As a library:

```python
from nyra_timing_benchmark import load_ground_truth, load_predictions, evaluate_dataset

gt = load_ground_truth("timit", data_root="/path/to/english_speech")
pred = load_predictions("my_preds.json")
result = evaluate_dataset(gt, pred.predictions, model="my_model", dataset="timit",
                          condition=pred.condition, metadata=pred.metadata)
o = result.overall
print(o["mae_ms"]["overall"], o["median_ae_ms"]["overall"], o["median_iou"], o["word_recall"])
```

Tests: `pip install -e ".[test]" && pytest tests`. Rebuild the tables and figures with
`python scripts/build_report.py --headline`.

## 📐 Metric definitions

**Normalization.** Words are lowercased and stripped of leading/trailing
punctuation (so `[UH]` → `uh`, `reti-` → `reti`); a few filler spellings are
canonicalised (`uhm` → `um`, `mm-hmm` → `hm`, ...).

**Scoring set.** Lexical words and fillers (`um`, `uh`, `hm`, ...) are scored.
Non-speech events are removed from *both* the reference and the prediction
before matching: Buckeye `laughter` (600 tokens; the other corpora have none)
and any bracketed/parenthesised tag that is not a filler (`[laughter]`,
`(cough)`, `<noise>`). They have no well-defined word boundaries and most systems
neither model nor emit them, so keeping them would penalise or reward systems
for a convention rather than for timing. The bare word `noise` is ordinary
speech and is kept. Excluded reference tokens are reported as
`num_gt_excluded_events`.

**Matching (one alignment for every metric).** Predicted words are aligned to
the reference by a single monotonic minimum-edit-distance alignment; only exact
(normalized) matches are timed, which decouples timing from transcription
errors. Ties between equally short edit paths are broken first by **keeping
more exact matches**, then by the **smallest summed boundary distance** of the
matches (time-mediated alignment). Without the time tie-break a repeated word
(`i i i want` vs. a predicted `i want`) was always paired with its *first*
reference occurrence wherever the model placed it (FluencyBank
`crisperwhisper_2.0_large` MAE 101.1 → 95.9 ms). Every metric below — including F1 —
is computed on this one set of matched pairs. (Earlier versions computed F1
with a separate greedy, order-free text+time match, which could pair a word
with a same-text reference word anywhere in the utterance.)

**Unit of counting: the word.** Every scored word contributes **exactly once**,
with one timing error \(e = (|\Delta_\text{start}| + |\Delta_\text{end}|)/2\)
and one IoU. Nothing is counted twice — Buckeye chunks do not overlap, sample
keys are unique, alignment is one-to-one, and (unlike pooling 2 boundaries per
word) the interior boundary shared by two adjacent words is not weighted twice
in the medians. The mean is the same either way; the median/P90 are not.

- **MAE / MedAE / P90** = mean / median / 90th percentile of \(e\) over
  matched words. Because \(e\) averages the onset and offset error, MAE here
  is not the onset-only error that some MFA papers report. `start` / `end` errors (mean, median, P90) and signed biases
  (positive = late) are reported separately, plus the per-sample (macro) MAE;
- **mIoU** / **MedIoU** = mean / median intersection-over-union of matched word
  intervals;
- **word recall** = matched words / reference words. ~100% for forced
  aligners; for transcription systems it is the share of words their timing
  numbers actually cover;
- **F1 @ collar** — a matched word is a *hit* if both its boundaries are within
  the collar. Precision = hits / predicted words, recall = hits / reference
  words. Missed, substituted and inserted words all cost F1, so it is the
  measure that is fair across forced aligners and transcription systems and
  under noise;
- **Collar accuracy (matched words)** — hits / matched words; timing-only.
  Stored as `f1_matched` in result JSON for backward compatibility, but it is
  an accuracy, not an F1.

Resolution: TIMIT and FluencyBank reference times are on a 10 ms grid (Buckeye
is finer) and most systems emit 10 or 20 ms frames (`qwen_fa`: 20 ms), so on
TIMIT/FluencyBank per-word medians move in 5 ms steps — differences below
10 ms are not meaningful there.

Default collars: `0.025, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5` seconds. Override with
`--collars 0.05,0.1,0.2`.

### Noise protocol

- Noise types: `gaussian` (white Gaussian noise) or any **noise category**: a
  directory of noise files under `--noise-dir` (e.g. `noise/babble/*.wav`). For
  a category, each sample gets a random excerpt of a random file from that
  directory, resampled to the speech rate and looped if shorter.
- SNR is set over the whole sample:
  \(\mathrm{SNR} = 10\log_{10}(P_\text{speech}/P_\text{noise})\) with
  \(P=\overline{x^2}\).
- Noise is deterministic per sample: the RNG is seeded from
  `(noise_seed, noise type, sample key)` and not the SNR, so all SNRs of a sweep
  share one noise realisation and only its gain changes. A mix that would clip
  is scaled down as a whole (SNR unchanged).
- Clean runs pass the original audio through untouched.

```bash
# Sweep one model over a noise x SNR grid (model loaded once).
nyra-timing robustness --dataset timit --model mfa \
  --noise gaussian --snrs clean,30,20,10,5,0 \
  --out results_robustness --save-predictions predictions_robustness

# Your own noise categories: noise/<category>/*.wav
nyra-timing robustness --dataset timit --model qwen_fa \
  --noise-dir /path/to/noise --noise babble,music,street --snrs clean,20,10,5,0 \
  --out results_robustness

# Write the noisy audio to disk, e.g. to listen to it or test outside the CLI.
nyra-timing make-noisy --dataset timit --noise gaussian --snrs 20,10,5,0 --out-dir noisy/

# Tables: one row per model, one column per condition.
nyra-timing compare results_robustness/*.json --pivot word_recall
```

## 📝 Citation

If you use the benchmark or its results, please cite it:

```bibtex
@misc{nyra_speech_timing_benchmark,
  title        = {Nyra Speech Timing Benchmark},
  author       = {Wagner, Laurin},
  organization = {nyra labs},
  year         = {2026},
  howpublished = {\url{https://github.com/nyrahealth/nyra_speech_timing_benchmark}}
}
```

The corpora keep their own licences and citations (Buckeye, FluencyBank, TIMIT); see their
distributors.
