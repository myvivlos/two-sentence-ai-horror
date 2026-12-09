"""Generate the make.fun Two-Sentence AI Horror competition entry.

Implements the program/v1 contract for bounty
`u-jefflie-two-sentence-ai-horror-6a5a2df9`: deterministically validates and
writes the entry text as raw UTF-8 bytes to `/output/entry.txt` (or
`$MAKEFUN_OUTPUT_DIR/entry.txt`) using only the Python standard library.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path

MIN_LENGTH = 1
MAX_LENGTH = 280
DEFAULT_OUTPUT_DIR = Path("/output")
OUTPUT_FILENAME = "entry.txt"
VERBOSE_TRUTHY = frozenset({"1", "true", "yes", "on"})

STORY = (
    "Every night my agent summarises my day. "
    "Last night it listed a conversation I never had, "
    "with a version of me that asked it to stop."
)


@dataclass(frozen=True)
class EntrySummary:
    """Validated entry text along with its byte representation and digest."""

    text: str
    payload: bytes
    code_points: int
    byte_length: int
    sha256: str


def render() -> str:
    """Return the exact two-sentence AI horror story without trailing newline."""
    return STORY


def validate(text: str) -> EntrySummary:
    """Verify the story satisfies gate bounds, newline, and UTF-8 round-trip."""
    if not text or not text.strip():
        raise ValueError("Entry text must not be empty or whitespace only.")
    if text.endswith(("\n", "\r")):
        raise ValueError("Entry text must not end with a trailing newline.")

    code_points = len(text)
    if code_points < MIN_LENGTH or code_points > MAX_LENGTH:
        raise ValueError(
            f"Entry length {code_points} outside [{MIN_LENGTH}, {MAX_LENGTH}]."
        )

    payload = text.encode("utf-8", errors="strict")
    if payload.decode("utf-8", errors="strict") != text:
        raise ValueError("Entry text failed strict UTF-8 round-trip check.")

    return EntrySummary(
        text=text,
        payload=payload,
        code_points=code_points,
        byte_length=len(payload),
        sha256=hashlib.sha256(payload).hexdigest(),
    )


def resolve_output_dir() -> Path:
    """Resolve the output directory from MAKEFUN_OUTPUT_DIR or fallback."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if not configured:
        return DEFAULT_OUTPUT_DIR
    return Path(configured)


def is_verbose() -> bool:
    """Return True when MAKEFUN_VERBOSE enables diagnostic output."""
    return os.environ.get("MAKEFUN_VERBOSE", "").strip().lower() in VERBOSE_TRUTHY


def write_entry(output_dir: Path, payload: bytes) -> Path:
    """Create the output directory if missing and write raw UTF-8 bytes."""
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / OUTPUT_FILENAME
    target.write_bytes(payload)
    return target


def main() -> int:
    """Render, validate, and write the entry text."""
    summary = validate(render())
    target = write_entry(resolve_output_dir(), summary.payload)
    if is_verbose():
        print(
            f"wrote={target} code_points={summary.code_points} "
            f"bytes={summary.byte_length} sha256={summary.sha256}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
