# Setup: adapters, environments and API keys

Everything needed to run the systems of the leaderboard yourself. The README covers installing the
package and scoring; this page covers the individual adapters.

```bash
pip install -e .
pip install -e ".[noise]"      # noise rendering / robustness runs
pip install -e ".[whisperx]"   # optional: built-in WhisperX adapter
pip install -e ".[fusealign]"  # optional: FuseAlign adapter
pip install -e ".[ciada]"      # optional: Ciada adapter
```

Noise rendering additionally uses `soundfile` and `scipy`.

## Local adapters

```bash
nyra-timing run --dataset timit --model mfa --num-samples 50 --out results/ --save-predictions predictions/
```

| model | kind | model id | optional dependency |
| --- | --- | --- | --- |
| `whisperx` | ASR + alignment | `large-v3-turbo` + wav2vec2 | `whisperx` |
| `canary` | free ASR w/ timestamps | `nvidia/canary-1b-v2` | `nemo_toolkit[asr]` |
| `granite_speech_plus` | free ASR w/ timestamps | `ibm-granite/granite-speech-4.1-2b-plus` | `transformers>=5.19`, `soundfile` |
| `nemotron_transcribe` | free ASR w/ timestamps | `nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B-FP8` | a vLLM server with NeMo Speech (see below) |
| `nemo_fa` | forced aligner | `stt_en_conformer_ctc_large` | `nemo_toolkit[asr]` |
| `ctc_segmentation` | forced aligner | `wav2vec2-base-960h` | `torchaudio`, `ctc-segmentation` |
| `qwen_fa` | forced aligner | `Qwen/Qwen3-ForcedAligner-0.6B` | `qwen-asr` |
| `fusealign` | forced aligner | `Zyphra/zyphra-fusealign-v2` (`fusealign-multilingual-v2`) | `fusealign-hub` (git, pinned in the `fusealign` extra) |
| `ciada` | forced aligner | inside the package (21 MB, CPU) | `ciada` (pinned in the `ciada` extra) |
| `mfa` | forced aligner | `english_mfa` | MFA binary + `english_mfa` model/dict |
| `mfa_widebeam` | forced aligner | `english_mfa`, beam 400 / retry beam 4000 | MFA binary + `english_mfa` model/dict |
| `mfa_arpa` | forced aligner | `english_us_arpa` | MFA binary + `english_us_arpa` model/dict |
| `mfa_arpa_widebeam` | forced aligner | `english_us_arpa`, beam 400 / retry beam 4000 | MFA binary + `english_us_arpa` model/dict |
| `crisperwhisper` | free ASR w/ attention timing | CrisperWhisper 2.0 large (`nyralabs/CrisperWhisper2.0_large`) | local `crisperwhisper` with `transformers` or `ct2` extras |
| `nyra_fa` | forced aligner | `nyralabs/nyra_forced_aligner_en` | `nyra-forced-aligner`, `espeak-ng` |
| `mms_fa` | forced aligner | torchaudio `MMS_FA` bundle | `torchaudio` |
| `mwa_buckeye` / `mwa_timit` | forced aligner | Multilingual-Word-Aligner, `buckeye` / `timit` model | MWA checkout in a separate venv (see below) |

**Forced aligners** (`nemo_fa`, `ctc_segmentation`, `qwen_fa`, `mfa`,
`nyra_fa`, `mms_fa`, `fusealign`, `ciada`, `mwa_*`) consume the
ground-truth words and only predict their timings; the `run` command passes the
reference text automatically. **Free ASR** models (`whisperx`, `canary`, `granite_speech_plus`, `nemotron_transcribe`,
`crisperwhisper`) emit their own words, which are then text-aligned to the
ground truth before scoring. `crisperwhisper` reads per-word times off the
decoder cross-attention via a Viterbi over the encoder frames, with the
mel-energy blank reshaped (`blank_gamma=3`, `blank_penalty=3`) so it does not
collapse words on conversational speech.

Adapters import their heavy dependencies lazily, so a missing/incompatible
dependency only fails when that model is requested (with a clear message).

### Environment notes for `ctc_segmentation` and `qwen_fa`

- **`ctc_segmentation`**: the wheel must match the active NumPy ABI. Rebuild it in
  place against NumPy 2:
  ```bash
  pip install --force-reinstall --no-deps --no-build-isolation --no-cache-dir ctc-segmentation
  ```
- **`qwen_fa`**: `qwen_asr` (0.0.6) needs an older `transformers` (~4.57) than the
  one NeMo/WhisperX require (5.x). Use a dedicated venv that reuses the system
  torch:
  ```bash
  python -m venv --system-site-packages /path/to/qwen_venv
  /path/to/qwen_venv/bin/pip install "transformers==4.57.1"
  /path/to/qwen_venv/bin/python -m nyra_timing_benchmark.cli run --dataset timit --model qwen_fa
  ```
  The adapter also installs a small compatibility shim so `qwen_asr`'s
  `@check_model_inputs()` decorator works on either transformers signature.
- **`fusealign`**: needs `transformers` ≥ 4.57 (Dia's text encoder) and `torch` ≥ 2.5.
  Use a dedicated venv (the runs here: Python 3.12, torch/torchaudio 2.8.0,
  transformers 4.57.3) and `pip install -e '.[fusealign]'`. The first load downloads
  the 1.34 GB checkpoint from `Zyphra/zyphra-fusealign-v2`. Clips over 30 s (only in
  FluencyBank) use the package's long-form path, which runs Whisper large-v3 for
  anchors.
- **`whisperx`**: PyTorch ≥2.6 defaults `torch.load(weights_only=True)`, which
  rejects pyannote's VAD checkpoint. The adapter allowlists the needed
  `omegaconf` globals and forces `weights_only=False` for the (trusted, local)
  VAD checkpoint at load time, so no manual intervention is required.
- **`mfa`** falls back to `soundfile` + `scipy` for audio prep when `torchaudio`
  is not installed.
- **`mwa_buckeye` / `mwa_timit`**: MWA needs an older `transformers`; the
  adapter runs it in worker subprocesses of a dedicated venv:
  ```bash
  git clone https://github.com/MLSpeech/Multilingual-Word-Aligner /path/to/mwa
  python -m venv --system-site-packages /path/to/mwa_venv
  /path/to/mwa_venv/bin/pip install "transformers==4.42.4" "tokenizers==0.19.1" \
    "huggingface-hub==0.23.4" uroman praatio seaborn
  MWA_PYTHON=/path/to/mwa_venv/bin/python MWA_REPO=/path/to/mwa MWA_WORKERS=7 \
    nyra-timing run --dataset timit --model mwa_buckeye
  ```
  MWA predicts only word end boundaries, so each word starts where the
  previous one ends and the first word starts at 0 s (pauses are attributed to
  the following word). Its dynamic-programming step runs on the CPU;
  `MWA_WORKERS` runs several worker processes in parallel (the speed test uses one).
  Characters outside `[a-z']` are dropped from the words it is given.

### `nemotron_transcribe`

The adapter is a client of a local vLLM server (`NEMOTRON_URL`, default
`http://127.0.0.1:8011`). Each clip is sent with NVIDIA's verbatim prompt
("Audio transcription. Language: as spoken. Wording: verbatim, including
fillers and repetitions. Formatting: punctuation and capitalization. Output:
transcript only."), temperature 0, reasoning off and
`capture_ctc_timestamps`. Set up vLLM 0.32.0 and NeMo Speech as in the
[model card](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B)
and serve the FP8 checkpoint (the BF16 weights do not fit in 48 GB):

```bash
VLLM_PLUGINS=nemo_speechlm VLLM_USE_V2_MODEL_RUNNER=0 \
vllm serve ./NVIDIA-Nemotron-3.5-Transcribe-30B-A4B-FP8 \
  --served-model-name nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B-FP8 --port 8011 \
  --trust-remote-code --dtype bfloat16 --gpu-memory-utilization 0.92 \
  --max-model-len 8192 --max-num-batched-tokens 4096 --max-num-seqs 32 \
  --enable-chunked-prefill --no-enable-prefix-caching --mamba-cache-mode none \
  --mm-processor-cache-gb 0 --no-async-scheduling \
  --limit-mm-per-prompt '{"audio":{"count":1,"length":120000000}}' \
  --reasoning-parser nemotron_v3 --trust-request-mm-kwargs \
  --middleware nemo.collections.speechlm2.vllm.salm.ctc_serving.ctc_timestamp_middleware
```

On the L40 used here, speculative decoding is off: its ReplaySSM kernels need
a Hopper GPU (sm_90). Decoding is greedy, so this does not change the output,
only the speed. With an NVIDIA driver older than CUDA 12.8, use the `+cu129`
vLLM wheel from the vLLM release page, a CUDA 12.9 `nvcc` as `CUDA_HOME` for
FlashInfer's JIT kernels, and remove `--compress-mode=size` and
`-Xfatbin=-compress-all` from `flashinfer/jit/core.py` (older drivers cannot
load size-compressed kernels).

### `whisperx` and `canary`

If `ctranslate2` in your environment has no working CUDA build, install the
wheel into a side directory and point it at torch's bundled cuDNN 9:

```bash
pip install --no-deps --target /path/to/ct2_pkgs ctranslate2==4.6.0
SP=$CONDA_PREFIX/lib/python3.11/site-packages/nvidia
PYTHONPATH=/path/to/ct2_pkgs LD_LIBRARY_PATH=$SP/cudnn/lib:$SP/cublas/lib \
  nyra-timing run --model whisperx --dataset timit
```

Canary (`nvidia/canary-1b-v2`, loaded as `EncDecMultiTaskModel`) unpacks
more than 12 GB into `TMPDIR` on every load; point `TMPDIR` at a large disk.
Cap `OMP_NUM_THREADS` (e.g. 4) when running several GPU models in parallel.

## Hosted API providers

Every hosted API is a built-in adapter, so `run`, `robustness` and `speed` work
for them like for local models; with `--save-predictions` the raw provider
responses are also stored under `<dir>/raw/`. Requests run concurrently with
retries (except in `speed`).

| `--model` | Provider / endpoint | Key |
| --- | --- | --- |
| `elevenlabs_fa` | ElevenLabs `POST /v1/forced-alignment` (reference words as `text`) | `ELEVENLABS_API_KEY` |
| `olign_v1` | Olewave `POST /olign/v1` (reference words as `transcript`), job polled every second, and words it reports as not spoken (`"spoken": false`, zero duration) count as missed | `OLIGN_KEY` |
| `fish_transcribe_1_pro` | Fish Audio `POST /v1/asr`, header `model: transcribe-1-pro` | `FISH_API_KEY` |
| `mai_transcribe_2` | OpenRouter `/audio/transcriptions`, `microsoft/mai-transcribe-2`, `transcribeStyle=verbatim` | `OPENROUTER_API_KEY` |
| `mai_transcribe_2.5` | same endpoint and options, `microsoft/mai-transcribe-2.5` | `OPENROUTER_API_KEY` |
| `assemblyai_u35_pro` | AssemblyAI async, `universal-3-5-pro` + verbatim prompt | `ASSEMBLYAI_API_KEY` |
| `assemblyai_u2_disfl` | AssemblyAI async, `universal-2`, `disfluencies=true` | `ASSEMBLYAI_API_KEY` |
| `cartesia_ink_whisper` | Cartesia batch `/stt`, `ink-whisper` | `CARTESIA_API_KEY` |
| `xai_grok_stt` | xAI Grok STT | `XAI_API_KEY` |
| `deepgram_nova3` | Deepgram `nova-3` | `DEEPGRAM_API_KEY` |
| `gemini_transcribe_1` | Gemini API `generate_content`, `gemini-transcribe-1`, default verbatim mode, `word_timestamp=true`, `language_codes=["en-US"]` | `GEMINI_API_KEY` |

Keys are read from the environment, or from a `.env` file whose path you set in `NYRA_ENV_FILE`.
`generation/` holds the standalone per-provider scripts used for the first runs
(see [`generation/README.md`](generation/README.md)). Providers without
word-level timestamps are not benchmarked: Cartesia `ink-2`, Inworld STT-1
(empty `wordTimestamps`) and Azure MAI-Transcribe-1.5 (segment-level only).

```bash
nyra-timing run --dataset buckeye --model fish_transcribe_1_pro \
  --out results_api --save-predictions predictions
# Resume after API errors: only missing samples are re-requested.
nyra-timing run --dataset buckeye --model fish_transcribe_1_pro \
  --out results_api --save-predictions predictions --resume
```

## Comparing models

```bash
nyra-timing compare results_full/*.json results_api/*.json                       # console table
nyra-timing compare results_full/*.json results_api/*.json --markdown \
  --collar-labels 50ms,100ms,200ms --output leaderboard.md                       # README tables
nyra-timing compare results_robustness/*.json --pivot medae                      # models x conditions
```

## Scoring

```bash
nyra-timing score --predictions my_preds.json --out results/        # dataset from the file
nyra-timing score --predictions predictions/*.json --out results/   # several at once
```
