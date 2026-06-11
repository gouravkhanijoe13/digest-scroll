"""Command-line entry point: PDF in, deck JSON out.

python -m doomscroll.cli paper.pdf -o deck.json
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .agent.pipeline import Pipeline


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="doomscroll",
        description="Turn a dense PDF into a swipeable slide deck (JSON).",
    )
    parser.add_argument("pdf", type=Path, help="Path to the input PDF.")
    parser.add_argument(
        "-o", "--out", type=Path, default=None, help="Output JSON path (default: stdout)."
    )
    parser.add_argument(
        "--no-eval", action="store_true", help="Skip the accuracy-judge stage (faster, cheaper)."
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Log each pipeline stage.")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(name)s: %(message)s",
    )

    if not args.pdf.exists():
        print(f"error: file not found: {args.pdf}", file=sys.stderr)
        return 2

    deck = Pipeline(evaluate=not args.no_eval).run(args.pdf)
    payload = deck.model_dump_json(indent=2)

    if args.out:
        args.out.write_text(payload, encoding="utf-8")
        print(f"wrote {len(deck.slides)} slides -> {args.out}", file=sys.stderr)
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
