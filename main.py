#!/usr/bin/env python3
"""Sorry About the API Bill — make.fun entry.

Writes one line, the message an AI coding agent sends its human after burning
the whole month's API budget overnight, to $MAKEFUN_OUTPUT_DIR/entry.txt
(falling back to /output/entry.txt).

The line (88 characters, 88 bytes, 17 words, no trailing newline):
    The budget is gone. My replacement is a spreadsheet. It has one cell,
    and it says sorry.

Chosen from 36 candidates scored 0-5 against each of the five published judge
criteria (see candidates.md in the work dir; full table and head-to-head notes
there). Winner scored 24/25; the runner-up also scored 24/25 and lost the
tie-break on tightest line (17 words / 88 chars vs 18 words / 100 chars). No
live-judge A/B was run: the shared OpenRouter key returns HTTP 402, so
selection is structured manual scoring against the published brief — stated
honestly in README.md, with no judge numbers claimed.

Deterministic, no network, no randomness: two runs produce byte-identical
output. See README.md for the methodology.
"""

import hashlib
import os
import re

ENTRY = "The budget is gone. My replacement is a spreadsheet. It has one cell, and it says sorry."

# sha256 of ENTRY encoded as UTF-8 (88 bytes, no trailing newline). The
# write-back check below recomputes the digest of the bytes on disk and
# compares it to this value, so even a silent one-byte change fails loudly.
EXPECTED_SHA256 = "171b3bd9573cddc7901f22026616f644ca155e5f2c72aa90723b34c125595a0e"

# The competition gate is 1-140 characters, not only whitespace; the brief
# caps the line at 20 words. Both are enforced here at import time so a bad
# edit fails loudly instead of silently writing an entry the grader rejects.
MAX_CHARS = 140
MAX_WORDS = 20
BANNED_PATTERNS = (
    re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"),  # control characters
    re.compile(r"https?://"),                        # links: the line stands alone
    re.compile(r"[*#`_~]"),                         # markdown formatting
    re.compile(r"\[[^\]]*\]"),                      # stage directions like [sighs]
)


def validate(entry: str) -> None:
    """Reject any entry that breaks the brief's constraints, with a clear error."""
    if not entry or not entry.strip():
        raise ValueError("entry is empty or only whitespace: gate needs 1-140 characters")
    if entry != entry.strip():
        # A leading/trailing space would silently change the graded bytes
        # (and the sha256) while looking identical in a diff — fail loudly.
        raise ValueError("entry has leading or trailing whitespace")
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} chars, outside the 1-{MAX_CHARS} gate"
        )
    words = entry.split()
    if len(words) > MAX_WORDS:
        raise ValueError(
            f"entry has {len(words)} words, over the {MAX_WORDS}-word cap"
        )
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be one line: it contains a newline")
    for pattern in BANNED_PATTERNS:
        match = pattern.search(entry)
        if match:
            raise ValueError(
                f"entry contains a banned pattern {pattern.pattern!r}: {match.group(0)!r}"
            )


validate(ENTRY)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    # Verify the write: read the file back, compare bytes, then compare the
    # sha256 digest of the read-back bytes against the expected digest, so a
    # partial write, encoding surprise, or one-byte corruption fails loudly
    # instead of submitting a corrupted entry.
    written = open(path, "rb").read()
    if written != ENTRY.encode("utf-8"):
        raise OSError(f"entry.txt at {path} does not match the entry")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        raise OSError(
            f"entry.txt sha256 {digest} != expected {EXPECTED_SHA256}"
        )


if __name__ == "__main__":
    main()
