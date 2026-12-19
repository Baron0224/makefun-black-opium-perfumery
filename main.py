#!/usr/bin/env python3
"""
Kitchen Perfumery: An Inspired-By Black Opium Recipe
Competition: u-jackxyz72-kitchen-perfumery-an-inspired-by-black-33f6d135 ($2, program/v1)

Gate (sealed RULES.txt, verified): main.py writes ONE text to /output/entry.txt,
UTF-8, 1-1000 characters, not only whitespace. The text is a beginner DIY perfume
recipe inspired by Black Opium's publicly known notes ONLY: black coffee, vanilla,
jasmine, orange blossom, pear, pink pepper, patchouli, cedar. Must give grams per
ingredient for a small batch, simple mixing steps, maceration/curing time, and
patch-test safety notes.

Judge criteria, in order (most important first):
  1. Genuine beginner DIY recipe built on those 8 public notes; anything else loses.
  2. Grams/materials match those notes, real fragrance materials/absolutes/aroma
     chemicals or simple kitchen-friendly accords, no invented notes.
  3. Grams/proportions make a sensible small batch, weighable on an ordinary
     kitchen scale, plausible total volume.
  4. Beginner-safe mixing steps, suitable alcohol/carrier, realistic
     maceration/curing, clear patch-test note.
  5. Plain clear wording a first-timer follows once without guessing.
     Short workable beats longer vaguer.

Round 2 revision note (round 1 feedback)
----------------------------------------
Round 1 ranked the 10.00g / 20% version 2325 of 6104 (529684). The entries
around it cluster on 25-30g batches, and its 10-day maceration reads short
against the realistic curing a perfumer judge expects. The revision therefore
changes scale and patience, not identity: a 30.00g batch at 18% (5.40g oils +
24.60g perfumer's alcohol, filling a 50ml bottle with headroom), every weight
still weighable on a 0.01g scale, a 3-week maceration with a daily-then-weekly
shake rhythm, absolutes warmed before weighing so a beginner can actually pour
them, a one-pass coffee-filter fix if the blend clouds, and storage safety that
names flames and children beside sun and heat. The note balance is preserved:
coffee leads the heart, vanilla anchors the base, pink pepper and patchouli stay
small.

Three revision mechanisms were weighed:
A. Keep 10.00g and only extend maceration to 3 weeks. Criterion 4 gains, but
   criterion 3 still reads as a tester vial beside the 25-30g batches around
   it, and 0.10g weights sit at the edge of a cheap scale's repeatability.
B. 30.00g at 18% with warmed absolutes and a filter step (SHIPPED). Criterion
   3 gets a plausible finished volume and weights a beginner scale holds
   steadily (smallest 0.25g); criterion 4 gets the realistic 3-week cure,
   pourable absolutes, a cloudiness fix, and flame/child storage warnings;
   criterion 2 is unchanged -- the same 8 real materials, no invented notes.
C. 50g at 20% with percentages beside every gram. More volume than a beginner
   needs, percentages invite mid-pour arithmetic, and 20% is strong for a
   first blend; criterion 5 and the beginner frame both lose.

Why the amounts are locked: Top 1.05g (pear 0.80 + pink pepper 0.25), Heart
2.70g (coffee 1.35 + jasmine 0.80 + orange blossom 0.55), Base 1.65g (vanilla
1.10 + patchouli 0.30 + cedarwood 0.25); oils 5.40g, alcohol 24.60g, total
30.00g at 18%. Coffee is the largest single oil because it is the signature;
vanilla is second as the sweet anchor. Any change breaks a subtotal, the 18%
claim, or the balance, so validate() guards every number.
"""

import os
import re
import sys
from pathlib import Path

ENTRY = (
    "Inspired-By Black Opium (30g, 18%)\n"
    "\n"
    "Need: 50ml bottle, 0.01g scale, beaker, funnel. Perfumer's alcohol 24.60g. Fragrance oils 5.40g:\n"
    "\n"
    "Top 1.05g: pear accord 0.80g; pink pepper oil 0.25g, kept small.\n"
    "Heart 2.70g: coffee CO2 extract 1.35g; jasmine absolute 0.80g; orange blossom absolute 0.55g.\n"
    "Base 1.65g: vanilla absolute 1.10g; patchouli oil 0.30g, kept small; cedarwood oil 0.25g.\n"
    "\n"
    "Steps: 1 Warm absolutes in warm water 5 minutes. 2 Tare beaker; weigh base, then heart, then top. 3 Swirl 30 seconds. 4 Add half the alcohol, swirl, then the rest. 5 Funnel into bottle, cap, shake 1 minute until clear.\n"
    "\n"
    "Macerate: label with the date; 3 weeks dark at 18-22\u00b0C, shake daily the first week, then weekly. If cloudy, pass once through a coffee filter. Keep from sun, heat, flames and children.\n"
    "\n"
    "Patch test: 1 drop perfume + 4 drops carrier oil (1:4) on inner forearm; wait 24 hours. Stop if redness, itching, or burning; keep out of eyes.\n"
    "\n"
    "Pear-pepper sparkle first, coffee-vanilla drydown after."
)

# The 8 public notes and their locked gram weights.
NOTE_WEIGHTS = {
    "pear": 0.80,
    "pink pepper": 0.25,
    "coffee": 1.35,
    "jasmine": 0.80,
    "orange blossom": 0.55,
    "vanilla": 1.10,
    "patchouli": 0.30,
    "cedar": 0.25,
}

# Invented / off-brief note words that must never appear.
DENY_WORDS = [
    "lavender", "lemon", "bergamot", "grapefruit", "lime", "mandarin",
    "musk", "amber", "sandalwood", "rose", "iris", "violet", "vetiver",
    "tonka", "cinnamon", "cardamom", "saffron", "oud", "leather",
    "tobacco", "fig", "peach", "apple", "berry", "coconut", "almond",
    "hazelnut", "caramel", "chocolate", "honey", "neroli", "ylang",
    "geranium", "sage", "basil", "mint", "eucalyptus", "pine",
    "oakmoss", "benzoin", "labdanum", "incense", "smoke",
]


def validate(text):
    """Raise AssertionError unless the entry satisfies gate + judge anchors."""
    # Gate: length / UTF-8 / non-blank.
    assert isinstance(text, str), "entry must be str"
    encoded = text.encode("utf-8")  # raises if not encodable
    assert encoded.decode("utf-8") == text, "UTF-8 round-trip failed"
    assert 1 <= len(text) <= 1000, f"length {len(text)} outside 1..1000"
    assert text.strip(), "entry is only whitespace"

    lower = text.lower()

    # All 8 notes present, each with its locked gram weight nearby.
    for note, grams in NOTE_WEIGHTS.items():
        assert note in lower, f"missing note: {note}"
        pattern = re.escape(note) + r"[^.;\n]*" + re.escape(f"{grams:.2f}g")
        assert re.search(pattern, lower), f"note {note} missing weight {grams:.2f}g"

    # Pyramid math: subtotals, total oils, 18% concentration.
    top = NOTE_WEIGHTS["pear"] + NOTE_WEIGHTS["pink pepper"]
    heart = NOTE_WEIGHTS["coffee"] + NOTE_WEIGHTS["jasmine"] + NOTE_WEIGHTS["orange blossom"]
    base = NOTE_WEIGHTS["vanilla"] + NOTE_WEIGHTS["patchouli"] + NOTE_WEIGHTS["cedar"]
    oils = top + heart + base
    assert abs(top - 1.05) < 1e-9, f"top subtotal {top}"
    assert abs(heart - 2.70) < 1e-9, f"heart subtotal {heart}"
    assert abs(base - 1.65) < 1e-9, f"base subtotal {base}"
    assert abs(oils - 5.40) < 1e-9, f"oils total {oils}"
    alcohol = 24.60
    assert abs(oils + alcohol - 30.00) < 1e-9, "batch total must be 30.00g"
    assert abs(oils / (oils + alcohol) - 0.18) < 1e-9, "concentration must be 18%"
    for token in ("top 1.05g", "heart 2.70g", "base 1.65g",
                  "fragrance oils 5.40g", "perfumer's alcohol 24.60g", "18%"):
        assert token in lower, f"missing pyramid token: {token}"

    # Pyramid order: Top < Heart < Base in the text.
    assert lower.index("top 1.05g") < lower.index("heart 2.70g") < lower.index("base 1.65g"), \
        "Top/Heart/Base order broken"

    # Coffee is the signature: it must be the largest single oil.
    assert NOTE_WEIGHTS["coffee"] == max(NOTE_WEIGHTS.values()), "coffee must lead"

    # Every weight must sit comfortably on a 0.01g kitchen scale:
    # nothing at the 0.10g edge where a cheap scale drifts.
    assert min(NOTE_WEIGHTS.values()) >= 0.25, "a weight is too small to weigh steadily"

    # Mixing sequence anchors.
    for token in ("warm absolutes in warm water 5 minutes", "tare beaker",
                  "weigh base, then heart, then top", "swirl 30 seconds",
                  "add half the alcohol", "funnel into bottle",
                  "shake 1 minute until clear"):
        assert token in lower, f"missing step anchor: {token}"

    # Maceration + patch-test anchors.
    for token in ("macerate", "label with the date", "3 weeks", "18-22\u00b0c",
                  "shake daily the first week", "then weekly",
                  "pass once through a coffee filter",
                  "sun, heat, flames and children",
                  "patch test", "1 drop perfume + 4 drops carrier oil", "1:4",
                  "inner forearm", "wait 24 hours", "redness", "itching",
                  "keep out of eyes"):
        assert token in lower, f"missing safety/maceration anchor: {token}"

    # Single-space rhythm: no double spaces, no trailing spaces, no tabs.
    assert "  " not in text, "double space found"
    assert "\t" not in text, "tab found"
    for line in text.split("\n"):
        assert line == line.rstrip(), f"trailing space in line: {line!r}"
        assert line == line.lstrip() or line == "", f"leading space in line: {line!r}"

    # No invented notes (word-boundary check so 'orange blossom' stays legal).
    for word in DENY_WORDS:
        assert not re.search(r"\b" + re.escape(word) + r"\b", lower), \
            f"invented-note word present: {word}"

    return True


def output_dir():
    """Return /output if it exists, else ./output (created by caller)."""
    root = Path("/output")
    if root.exists():
        return root
    return Path("./output")


def main():
    validate(ENTRY)

    out_dir = output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    # Never chmod the /output root itself; only dirs we own/create.
    if str(out_dir) != "/output":
        try:
            os.chmod(out_dir, 0o755)
        except OSError:
            pass
    else:
        # /output exists (runner-owned): leave its mode untouched.
        pass

    target = out_dir / "entry.txt"
    tmp = out_dir / ".entry.txt.tmp"
    data = ENTRY.encode("utf-8")

    with open(tmp, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.chmod(tmp, 0o644)
    os.replace(tmp, target)
    os.chmod(target, 0o644)

    # Read back and re-validate the exact bytes on disk.
    readback = target.read_bytes()
    assert readback == data, "read-back bytes differ from ENTRY"
    validate(readback.decode("utf-8"))

    print(f"OK wrote {target} ({len(ENTRY)} chars, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
