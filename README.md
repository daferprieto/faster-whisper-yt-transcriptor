# ytvtrans

Transcribes YouTube videos into JSON Lines with local speech recognition. Runs on CPU or GPU, keeps the provenance of every transcript, and measures its own accuracy in WER and CER.

## Requirements

- miniforge, miniconda, or any Python 3.12 interpreter
- `ffmpeg` on `PATH`
- ~2 GB of disk for the `turbo` model on first run
- CPU is enough: `turbo` in int8 ran 3.5× faster than realtime on 16 cores

## Install

```sh
make env     # conda env `ytvtrans`, or .venv when conda is absent
make test
make doctor  # interpreter, package versions, device
```

## Usage

```sh
ytvtrans transcribe "https://www.youtube.com/watch?v=VIDEO"      # JSON Lines to stdout
ytvtrans transcribe URL -o out/transcripts.jsonl --srt out/srt    # append, plus subtitles
ytvtrans run urls.txt -o out/transcripts.jsonl                    # resumable batch
ytvtrans eval --pred out/transcripts.jsonl --ref gold.jsonl       # WER/CER per video
```

`run` skips the videos already present in the output file, retries each URL three times with backoff, and keeps going after a failure. `-` reads URLs from stdin.

| Option | Default | Effect |
|---|---|---|
| `--engine` | `auto` | `auto`, `whisper`, `captions`, `crisper` |
| `--model` | `turbo` | faster-whisper size or a local model path |
| `--language` | detected | ISO code; pinning it is more stable than detection |
| `--device`, `--compute-type` | `auto` | `cpu`, `cuda`; `int8`, `float16`, `int8_float16` |
| `--hotwords FILE` | none | vocabulary to favour, one term per line |
| `--srt DIR` | none | one SubRip file per video |
| `--keep-audio DIR` | deleted | keep the downloaded media |

## Engines

| Engine | Source | When it wins |
|---|---|---|
| `whisper` | faster-whisper `turbo` via CTranslate2, VAD, batched, word timestamps | Default. Best on jargon and accented speech |
| `captions` | subtitles published by YouTube, human-made preferred | Seconds instead of minutes, free. Fails on neologisms |
| `crisper` | CrisperWhisper, intended-text mode | Numbers, dates, and emails written the way you would write them |
| `auto` | `captions` when a human-made track exists, else `whisper` | Mixed corpora |

`crisper` needs `pip install "ytvtrans[crisper]"`.

## Accuracy

Whisper's defaults are tuned for English media, so this tool changes four of them:

- **VAD before decoding**, with 500 ms of tolerated silence: silence is where Whisper hallucinates.
- **`condition_on_previous_text` off** and `hallucination_silence_threshold=2.0`: no repetition loops, no invented text after a pause.
- **`hotwords` instead of a long `initial_prompt`**: the prompt is truncated at 224 tokens, hotwords are not. Product names, acronyms, and jargon go in a text file.
- **Original audio, no mp3 transcode**: the downloaded stream goes straight to PyAV, so the model hears what YouTube served.

Measure instead of guessing. `ytvtrans eval` reports WER and CER, normalized to lowercase without punctuation, matched by video id. Measured here on `jNQXAC9IVRw` (19 s, English), `turbo` against the auto-generated YouTube track:

```text
video_id    words  wer     cer
jNQXAC9IVRw 41     0.1463  0.1298
TOTAL       41     0.1463  0.1298
```

That reference is itself machine output, so treat it as a regression guard, not as ground truth. For real numbers, build the reference from human-made subtitles and correct it by hand:

```sh
ytvtrans transcribe URL --engine captions -o gold.jsonl   # then edit the text
ytvtrans eval --pred out/transcripts.jsonl --ref gold.jsonl
```

## Output

One JSON object per video, compatible with LangChain `Document(**record)`:

```json
{"id": null, "type": "Document",
 "page_content": "texto del video",
 "metadata": {"source": "...", "video_id": "...", "title": "...", "description": "...",
              "duration": 146, "language": "es", "engine": "whisper", "model": "turbo",
              "is_generated": false}}
```

`page_content` holds the transcript only; title and description travel in `metadata`.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

## Environment

Every Python command runs inside the project environment. `scripts/env.sh` prints the interpreter; `make env` creates it. See [AGENTS.md](AGENTS.md).
