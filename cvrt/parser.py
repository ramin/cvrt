from __future__ import annotations

import argparse
import os


def default_workers() -> int:
    return max(1, min(4, os.cpu_count() or 1))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Walk a directory tree and convert .avi/.wmv/.mkv/.mvk files to .mp4."
        )
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=None,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--source",
        default=None,
        help="Directory to scan recursively. Defaults to the current directory.",
    )
    parser.add_argument(
        "--crf",
        type=int,
        default=18,
        help="x264 CRF value. Lower means higher quality. Default: 18.",
    )
    parser.add_argument(
        "--preset",
        default="slow",
        help="x264 preset to use. Default: slow.",
    )
    parser.add_argument(
        "--audio-bitrate",
        default="192k",
        help="AAC audio bitrate. Default: 192k.",
    )
    parser.add_argument(
        "--reprocess",
        "--overwrite",
        dest="reprocess",
        action="store_true",
        help="Re-encode files even when the target .mp4 already exists.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be converted without running ffmpeg.",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip the confirmation prompt and start converting immediately.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=default_workers(),
        help=(
            "Number of ffmpeg jobs to run at the same time. "
            f"Default: {default_workers()}."
        ),
    )
    return parser
