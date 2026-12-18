#!/usr/bin/env python3
"""Write one cold brew concentrate recipe to ``entry.txt``.

The recipe is a fixed, tournament-winning text: a 1:5 coffee-to-water
concentrate (100g to 500g), a breadcrumb-size coarse grind, a timed
10-second stir, a 16-hour fridge steep, paper straining without
squeezing the grounds (the anti-bitterness secret: squeezing pushes
bitter fines through), and a 1:2 concentrate-to-water/milk dilution.
It is validated against the 180-character, single-line cap and written
atomically with mode 0644. No network, no randomness, no input.
"""

import os
import tempfile

ENTRY = (
    "100g coarse coffee (breadcrumb-size) + 500g cold water in jar: "
    "stir 10s, cover, fridge 16h. Paper-strain; never squeeze grounds "
    "(fines=bitter). Dilute 1:2 concentrate:water/milk."
)
MAX_CHARS = 180
DEFAULT_OUTPUT_DIR = "/output"


def validate(entry: str) -> None:
    """Enforce the gate: 1-180 UTF-8 characters, one line, not blank."""
    if not entry.strip():
        raise ValueError("entry must not be blank")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if len(entry) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} characters, cap is {MAX_CHARS}"
        )
    entry.encode("utf-8")  # raises if not encodable as UTF-8


def write_atomically(output_dir: str, text: str) -> str:
    """Write ``text`` to ``<output_dir>/entry.txt`` atomically, mode 0644."""
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")

    fd, tmp_path = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        # mkstemp creates the file 0600; set the final mode before the
        # replace so entry.txt is never visible with the wrong mode.
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise
    return target


def main() -> None:
    validate(ENTRY)
    output_dir = os.environ.get("OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    write_atomically(output_dir, ENTRY)


if __name__ == "__main__":
    main()
