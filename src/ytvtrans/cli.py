"""Command line entry point."""

import argparse
import importlib.metadata
import shutil
import sys
from pathlib import Path

from . import __version__
from .batch import run_batch
from .config import ENGINES, Config
from .evaluate import score_records, summary
from .hotwords import load_hotwords
from .store import read_jsonl, write_jsonl
from .transcribe import transcribe_url


def main(argv: list[str] | None = None) -> int:
    """Run a subcommand and return its exit code."""
    args = _parse_args(argv)
    try:
        return args.handler(args)
    except (ValueError, RuntimeError, KeyError, FileNotFoundError) as error:
        print(f"ytvtrans: {error}", file=sys.stderr)
        return 1


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="ytvtrans", description="Transcribe YouTube videos.")
    parser.add_argument("--version", action="version", version=f"ytvtrans {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    single = sub.add_parser("transcribe", help="transcribe the given URLs")
    single.add_argument("urls", nargs="+", metavar="URL")
    single.set_defaults(file=None)
    _add_transcribe_options(single)

    batch = sub.add_parser("run", help="transcribe the URLs of a file or stdin")
    batch.add_argument("file", metavar="FILE", help="one URL per line, - for stdin")
    _add_transcribe_options(batch)

    evaluate = sub.add_parser("eval", help="compare transcripts against a reference")
    evaluate.add_argument("--pred", required=True, type=Path, metavar="FILE")
    evaluate.add_argument("--ref", required=True, type=Path, metavar="FILE")
    evaluate.set_defaults(handler=_cmd_eval)

    doctor = sub.add_parser("doctor", help="report the environment")
    doctor.set_defaults(handler=_cmd_doctor)
    return parser.parse_args(argv)


def _add_transcribe_options(parser: argparse.ArgumentParser) -> None:
    parser.set_defaults(handler=_cmd_transcribe)
    parser.add_argument("--engine", choices=ENGINES, default="auto")
    parser.add_argument("--model", default="turbo", help="faster-whisper size or model path")
    parser.add_argument("--language", default=None, help="ISO code; detected when omitted")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--compute-type", default="auto", help="int8, float16, int8_float16")
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--cpu-threads", type=int, default=0, help="0 lets CTranslate2 decide")
    parser.add_argument(
        "--hotwords", type=Path, metavar="FILE", help="terms to favour, one per line"
    )
    parser.add_argument(
        "-o", "--out", type=Path, metavar="FILE", help="JSON Lines output; stdout if omitted"
    )
    parser.add_argument("--srt", type=Path, metavar="DIR", help="also write one .srt per video")
    parser.add_argument("--keep-audio", type=Path, metavar="DIR", help="keep the downloaded audio")
    parser.add_argument("--retries", type=int, default=3)


def _cmd_transcribe(args: argparse.Namespace) -> int:
    urls = _read_urls(args.file) if args.file else args.urls
    config = _config(args)
    if args.out is None:
        records = [transcribe_one(url, config, args) for url in urls]
        write_jsonl(records, None)
        return 0
    failures = run_batch(
        urls, config, args.out, keep_audio=args.keep_audio, srt_dir=args.srt, retries=args.retries
    )
    return 1 if failures else 0


def transcribe_one(url: str, config: Config, args: argparse.Namespace) -> dict:
    """Transcribe a URL without the batch bookkeeping."""
    return transcribe_url(url, config, keep_audio=args.keep_audio, srt_dir=args.srt)


def _read_urls(path: str) -> list[str]:
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    return [line.strip() for line in text.splitlines() if line.strip() and not line.startswith("#")]


def _config(args: argparse.Namespace) -> Config:
    return Config(
        engine=args.engine,
        model=args.model,
        language=args.language,
        device=args.device,
        compute_type=args.compute_type,
        beam_size=args.beam_size,
        batch_size=args.batch_size,
        cpu_threads=args.cpu_threads,
        hotwords=load_hotwords(args.hotwords) if args.hotwords else "",
    )


def _cmd_eval(args: argparse.Namespace) -> int:
    scores = score_records(read_jsonl(args.pred), read_jsonl(args.ref))
    print("video_id\twords\twer\tcer")
    for score in scores:
        print(f"{score.video_id}\t{score.words}\t{score.wer:.4f}\t{score.cer:.4f}")
    total = summary(scores)
    print(f"TOTAL\t{total['words']}\t{total['wer']:.4f}\t{total['cer']:.4f}")
    return 0


def _cmd_doctor(_args: argparse.Namespace) -> int:
    print(f"python\t\t{sys.version.split()[0]}\t{sys.executable}")
    print(f"prefix\t\t{sys.prefix}")
    packages = ("faster-whisper", "yt-dlp", "youtube-transcript-api", "jiwer", "crisperwhisper")
    for package in packages:
        print(f"{package}\t{_package_version(package)}")
    print(f"ffmpeg\t\t{shutil.which('ffmpeg') or 'missing'}")
    config = Config()
    print(f"device\t\t{config.resolved_device()} / {config.resolved_compute_type()}")
    return 0


def _package_version(package: str) -> str:
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return "missing"


if __name__ == "__main__":
    sys.exit(main())
