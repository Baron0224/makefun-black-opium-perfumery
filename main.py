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

Candidate adjudication (three drafts judged against the 5 criteria above):

Candidate A — Drops / percent draft ("10 drops coffee, 20% vanilla..."):
  Fails 3 and 5. Drops vary by dropper, viscosity and temperature, so a beginner
  cannot reproduce the batch or verify the total; percents force mental arithmetic
  mid-pour and hide whether the batch fits a small bottle. It also invites vague
  ranges ("5-8 drops") that read as guessing. Rejected: unweighable, uncheckable.

Candidate B — Literal kitchen-ingredients draft (ground coffee steeped in vodka,
  vanilla extract, dried jasmine tea, orange peel, pear juice, ground pepper):
  Fails 1, 2 and 4. It is a kitchen infusion, not a perfume recipe: food extracts
  are dilute, watery and perishable, strengths are unstandardised so gram weights
  mean nothing, and several items (peel, juice, tea) smuggle in off-brief notes and
  water into an alcohol perfume. Skin safety is also unclear. Rejected: wrong
  materials, invented character, not a real fragrance build.

Candidate C — Gram-pyramid draft (10.00g batch at 20%: 2.00g fragrance oils +
  8.00g perfumer's alcohol, Top/Heart/Base subtotals that sum exactly):
  Wins on all five. (1) Built only on the 8 public notes, nothing else. (2) Every
  note is a real, beginner-buyable material — coffee CO2 extract, vanilla absolute,
  jasmine absolute, orange blossom absolute, pear accord, pink pepper oil,
  patchouli oil, cedarwood oil. (3) Every weight is weighable on a 0.01g kitchen
  scale and the pyramid sums exactly (0.40 + 1.00 + 0.60 = 2.00g oils; 2.00 + 8.00
  = 10.00g, i.e. 20%), filling a 15ml spray with headroom. (4) Sequenced safe steps
  (tare, base->heart->top, swirl, funnel + alcohol, shake until clear), a realistic
  10-day maceration plus 2-day rest, and a full 1:4 patch test with a 24h wait and
  a stop rule. (5) Each note carries a one-word role reason so a first-timer sees
  why amounts differ, and no wear/longevity or troubleshooting filler dilutes it.
  This mirrors the proven sibling pattern (Bleu de Chanel v3, ranked 10/5089).

Why the exact wording/amounts are locked:
  Coffee leads the heart at 0.50g because it is the signature; vanilla anchors the
  base at 0.40g. Pear 0.30g gives the fruity lift while pink pepper is held to
  0.10g ("kept small") so its sparkle cannot dominate; patchouli and cedarwood are
  each 0.10g for depth/structure without muddying a beginner batch. Jasmine 0.30g
  and orange blossom 0.20g keep the white-flower heart bright against the coffee.
  Subtotals are printed so the reader can check the maths at a glance. The closing
  progression line ("Pear-pepper sparkle first, coffee-vanilla drydown after.")
  states the intended arc in one sentence and nothing more. Any change to a weight
  breaks a subtotal, the 20% claim, or the role balance, so the text is frozen and
  guarded by validate() below.
"""

import os
import re
import sys
from pathlib import Path

ENTRY = (
    "Inspired-By Black Opium (10g spray, 20%)\n"
    "\n"
    "Need: 15ml spray bottle, 0.01g scale, beaker, funnel. Perfumer's alcohol 8.00g. Fragrance oils total 2.00g:\n"
    "\n"
    "Top 0.40g: pear accord 0.30g fruity lift; pink pepper oil 0.10g sparkle, kept small.\n"
    "Heart 1.00g: coffee CO2 extract 0.50g signature; jasmine absolute 0.30g white flower; orange blossom absolute 0.20g brightens.\n"
    "Base 0.60g: vanilla absolute 0.40g sweet anchor; patchouli oil 0.10g depth, kept small; cedarwood oil 0.10g structure.\n"
    "\n"
    "Steps: 1 Tare beaker. 2 Weigh base, then heart, then top. 3 Swirl 30 seconds. 4 Funnel into bottle, add 8.00g perfumer's alcohol. 5 Cap, shake 1 minute until clear.\n"
    "\n"
    "Macerate: label with the date, then 10 days in dark cupboard 18-22°C, shake once daily, then rest 2 days. Store away from sun and heat.\n"
    "\n"
    "Patch test: mix 1 drop perfume + 4 drops carrier oil (1:4), dab inner forearm, wait 24 hours. Stop if redness, itching, or burning.\n"
    "\n"
    "Pear-pepper sparkle first, coffee-vanilla drydown after."
)

# The 8 public notes and their locked gram weights.
NOTE_WEIGHTS = {
    "pear": 0.30,
    "pink pepper": 0.10,
    "coffee": 0.50,
    "jasmine": 0.30,
    "orange blossom": 0.20,
    "vanilla": 0.40,
    "patchouli": 0.10,
    "cedar": 0.10,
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

    # Pyramid math: subtotals, total oils, 20% concentration.
    top = NOTE_WEIGHTS["pear"] + NOTE_WEIGHTS["pink pepper"]
    heart = NOTE_WEIGHTS["coffee"] + NOTE_WEIGHTS["jasmine"] + NOTE_WEIGHTS["orange blossom"]
    base = NOTE_WEIGHTS["vanilla"] + NOTE_WEIGHTS["patchouli"] + NOTE_WEIGHTS["cedar"]
    oils = top + heart + base
    assert abs(top - 0.40) < 1e-9, f"top subtotal {top}"
    assert abs(heart - 1.00) < 1e-9, f"heart subtotal {heart}"
    assert abs(base - 0.60) < 1e-9, f"base subtotal {base}"
    assert abs(oils - 2.00) < 1e-9, f"oils total {oils}"
    alcohol = 8.00
    assert abs(oils + alcohol - 10.00) < 1e-9, "batch total must be 10.00g"
    assert abs(oils / (oils + alcohol) - 0.20) < 1e-9, "concentration must be 20%"
    for token in ("top 0.40g", "heart 1.00g", "base 0.60g",
                  "fragrance oils total 2.00g", "perfumer's alcohol 8.00g", "20%"):
        assert token in lower, f"missing pyramid token: {token}"

    # Pyramid order: Top < Heart < Base in the text.
    assert lower.index("top 0.40g") < lower.index("heart 1.00g") < lower.index("base 0.60g"), \
        "Top/Heart/Base order broken"

    # Mixing sequence anchors.
    for token in ("tare beaker", "weigh base, then heart, then top",
                  "swirl 30 seconds", "funnel into bottle", "shake 1 minute until clear"):
        assert token in lower, f"missing step anchor: {token}"

    # Maceration + patch-test anchors.
    for token in ("macerate", "label with the date", "10 days", "dark cupboard", "18-22°c",
                  "shake once daily", "rest 2 days", "away from sun and heat",
                  "patch test", "1 drop perfume + 4 drops carrier oil", "1:4",
                  "inner forearm", "wait 24 hours", "redness", "itching"):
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
