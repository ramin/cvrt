from __future__ import annotations

from pathlib import Path
import sys
from typing import Sequence

from .console import log
from .ffmpeg import ffmpeg_available
from .parser import build_parser
from .workflow import confirm_queue, queue_jobs, run_conversions


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not ffmpeg_available():
        print("ffmpeg was not found in PATH.", file=sys.stderr)
        return 1

    source_arg = args.source if args.source is not None else args.root
    root = Path(source_arg or ".").expanduser().resolve()
    if not root.exists():
        print(f"Path does not exist: {root}", file=sys.stderr)
        return 1
    if not root.is_dir():
        print(f"Path is not a directory: {root}", file=sys.stderr)
        return 1
    if args.workers < 1:
        print("--workers must be at least 1.", file=sys.stderr)
        return 1

    queued, skipped, matched_sources = queue_jobs(root, reprocess=args.reprocess)

    if args.dry_run:
        log(
            f"Done. converted=0 skipped={skipped} failed=0 queued={len(queued)} dry_run=yes"
        )
        return 0

    if not queued:
        if matched_sources == 0:
            log(
                "No matching source files found. "
                "Expected one of: .avi, .wmv, .mkv, .mvk"
            )
        elif skipped > 0:
            log(
                "No files were queued because matching .mp4 targets already exist. "
                "Use --reprocess to force conversion."
            )
        log(f"Done. converted=0 skipped={skipped} failed=0")
        return 0

    if not args.yes and not confirm_queue(root, queued, args.workers):
        log("Cancelled. No files were converted.")
        return 0

    converted, failed = run_conversions(
        root,
        queued,
        workers=args.workers,
        crf=args.crf,
        preset=args.preset,
        audio_bitrate=args.audio_bitrate,
        reprocess=args.reprocess,
    )
    log(
        f"Done. converted={converted} skipped={skipped} failed={failed}",
        err=failed > 0,
    )
    return 1 if failed else 0
