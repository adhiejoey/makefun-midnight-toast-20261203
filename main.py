#!/usr/bin/env python3
"""Publish the salted-honey midnight toast recipe.

The recipe lives in entry.txt next to this file. This script reads
it, checks it against the bounty gate -- UTF-8 text, 1 to 600
characters, not blank, built on a single slice of bread -- and
copies it byte for byte into the grader's output directory
(MAKEFUN_OUTPUT_DIR, or /output when that is unset).

Standard library only.
"""

import os
import sys
from pathlib import Path

# The bounty allows at most six hundred characters per entry.
LIMIT = 600

# A midnight toast starts from one slice of bread, so the recipe
# has to say so.
BREAD_PHRASE = "slice of bread"


def die(message):
    """Report a problem on stderr and hand back a failing status."""
    print(f"midnight-toast: {message}", file=sys.stderr)
    return 1


def fetch_recipe(base_dir):
    """Return (raw bytes, decoded text) for entry.txt, or (None, None)."""
    path = base_dir / "entry.txt"
    try:
        blob = path.read_bytes()
    except OSError as exc:
        die(f"cannot read {path}: {exc}")
        return None, None
    try:
        recipe = blob.decode("utf-8")
    except UnicodeDecodeError as exc:
        die(f"entry.txt is not valid UTF-8: {exc}")
        return None, None
    return blob, recipe


def fits_gate(recipe):
    """Check the recipe against the bounty gate; 0 means it passes."""
    if not recipe.strip():
        return die("recipe is empty or only whitespace")
    if len(recipe) > LIMIT:
        return die(
            f"recipe is {len(recipe)} characters, over the "
            f"{LIMIT}-character limit"
        )
    if BREAD_PHRASE not in recipe:
        return die("recipe must be built on one slice of bread")
    if "\r" in recipe:
        return die("recipe must use plain newlines, no carriage returns")
    lowered = recipe.lower()
    for pantry_item in ("butter", "honey"):
        if pantry_item not in lowered:
            return die(f"recipe never mentions its {pantry_item}")
    return 0


def deliver(blob, recipe):
    """Copy the recipe bytes into the output directory, then verify."""
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / "entry.txt"
        target.write_bytes(blob)
    except OSError as exc:
        return die(f"cannot write output: {exc}")
    if target.read_bytes() != blob:
        return die("output file does not match entry.txt")
    print(
        f"midnight-toast: wrote {len(recipe)}-character recipe to {target}"
    )
    return 0


def run():
    base_dir = Path(__file__).resolve().parent
    blob, recipe = fetch_recipe(base_dir)
    if blob is None:
        return 1
    if fits_gate(recipe) != 0:
        return 1
    return deliver(blob, recipe)


if __name__ == "__main__":
    raise SystemExit(run())
