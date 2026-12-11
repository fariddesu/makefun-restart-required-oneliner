"""Emit the brutally honest one-line restart-required popup for make.fun."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

POPUP_LINE = (
    "Restart required to update \u2014 your 47 open tabs will be fine, "
    "probably, we didn't actually check."
)
CHAR_LIMIT = 199
SANDBOX_ARTIFACT = Path("/output/entry.txt")


def build_popup() -> str:
    text = POPUP_LINE
    if not text.strip():
        raise ValueError("Popup text cannot be blank.")
    if "\n" in text or "\r" in text:
        raise ValueError("Popup text must be a single line.")
    if len(text) > CHAR_LIMIT:
        raise ValueError(f"Popup exceeds {CHAR_LIMIT} characters: {len(text)}")
    # Confirm clean UTF-8 round-trip for the grading gate.
    encoded = text.encode("utf-8")
    if encoded.decode("utf-8") != text:
        raise ValueError("Popup failed UTF-8 round-trip verification.")
    return text


def target_path(explicit: str | None) -> Path | None:
    if explicit:
        return Path(explicit)
    override = os.environ.get("ENTRY_OUT_PATH")
    if override:
        return Path(override)
    if os.name != "nt" or SANDBOX_ARTIFACT.parent.is_dir():
        return SANDBOX_ARTIFACT
    return None


def write_artifact(dest: Path, text: str) -> bytes:
    payload = text.encode("utf-8")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(payload)
    written = dest.read_bytes()
    if written != payload:
        raise IOError(f"Artifact mismatch after write: {dest}")
    return written


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Write the one-line restart-required popup to /output/entry.txt."
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Optional output path (defaults to /output/entry.txt in Linux sandbox).",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Print character and UTF-8 byte count diagnostics to stderr.",
    )
    return parser.parse_args(argv)


def run(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    message = build_popup()
    dest = target_path(args.out)
    payload = message.encode("utf-8")
    if dest is not None:
        payload = write_artifact(dest, message)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(message + "\n")
    if args.verify:
        sys.stderr.write(
            f"verified: {len(message)} chars, {len(payload)} utf-8 bytes\n"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
