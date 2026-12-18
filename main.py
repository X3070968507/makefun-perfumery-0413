#!/usr/bin/env python3
"""Write a beginner Black Opium-inspired perfume recipe to /output/entry.txt.

A 30 g batch covering the publicly known notes: black coffee, vanilla,
jasmine, orange blossom, pear, pink pepper, patchouli and cedar.
Validates length and note coverage, writes UTF-8 with a trailing
newline at mode 0644, reads it back, and prints it. ENTRY_OUTPUT_DIR
redirects the output directory for local testing.
"""

import os
import sys
import unicodedata

RECIPE = """Midnight Coffee Vanilla - 30 g beginner batch, inspired by Black Opium's public notes.
Weigh into a clean glass bottle on a 0.01 g scale, base first:
Base: vanilla absolute 10% in alcohol 3.0 g, patchouli oil 0.9 g, cedarwood oil 0.6 g.
Heart: jasmine absolute 10% 2.4 g, orange blossom absolute 10% 1.8 g, coffee CO2 extract 1.2 g.
Top: pear aroma blend 0.6 g, pink pepper oil 0.3 g.
Add perfumer's alcohol 19.2 g (total 30.0 g). Cap and shake 1 minute until clear; if cloudy, rest overnight and shake again.
Macerate sealed in a cool dark cupboard 4 weeks, shaking gently weekly; coffee and vanilla round out, pepper softens. Rest 1 more week, filter through a coffee filter into a spray bottle, cure 3 days before first wear.
Safety: patch-test one dab on the inner elbow, wait 24 hours, stop if redness or itching occurs. Keep off broken skin and away from eyes, never ingest, keep from flames (flammable), and check each supplier's IFRA skin-use limit before wearing."""

MAX_CHARS = 1000
REQUIRED_NOTES = (
    "coffee", "vanilla", "jasmine", "orange blossom",
    "pear", "pink pepper", "patchouli", "cedar",
)
INGREDIENT_GRAMS = (3.0, 0.9, 0.6, 2.4, 1.8, 1.2, 0.6, 0.3, 19.2)
BATCH_GRAMS = 30.0


def validate(text):
    """Raise ValueError unless text is a clean recipe within limits."""
    if not text or text != text.strip():
        raise ValueError("recipe must be non-empty without outer whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError("recipe is %d chars, over %d" % (len(text), MAX_CHARS))
    for char in text:
        if char != "\n" and unicodedata.category(char) == "Cc":
            raise ValueError("recipe contains a control character")
    lowered = text.lower()
    missing = [n for n in REQUIRED_NOTES if n not in lowered]
    if missing:
        raise ValueError("missing notes: %s" % ", ".join(missing))
    total = round(sum(INGREDIENT_GRAMS), 2)
    if total != BATCH_GRAMS:
        raise ValueError("grams sum to %.2f, expected %.2f" % (total, BATCH_GRAMS))
    for grams in INGREDIENT_GRAMS:
        if "%.1f g" % grams not in text:
            raise ValueError("recipe text lacks %.1f g" % grams)
    return text


def write_entry(output_dir, text):
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    data = (text + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.fchmod(fd, 0o644)
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
    finally:
        os.close(fd)
    os.chmod(path, 0o644)
    return path


def main():
    text = validate(RECIPE)
    output_dir = os.environ.get("ENTRY_OUTPUT_DIR") or "/output"
    try:
        path = write_entry(output_dir, text)
    except PermissionError:
        path = write_entry(os.path.join(".", "output"), text)
    with open(path, "rb") as handle:
        if handle.read() != (text + "\n").encode("utf-8"):
            raise IOError("written entry does not match recipe")
    mode = os.stat(path).st_mode & 0o777
    if mode != 0o644:
        raise IOError("entry mode is %04o, expected 0644" % mode)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
