"""Bitcoin Price Call: one number, one case.

Entry for make.fun bounty
``u-azazex-bitcoin-price-call-one-number-one-case-95e06b78``
("Bitcoin Price Call: One Number, One Case").

The entry is a single line of text, 1-280 characters: a specific
BTC/USD price for 21:00 WIB (14:00 UTC) on 5 December 2026 plus
one to two sentences of reasoning.

Gate enforced here before writing:

* the derivation check -- the 3 Dec 2026 flush ran from a high of
  $59,500 down to a low of $50,730.  A 38.2% Fibonacci retracement
  of that drop is $50,730 + 0.382 * ($59,500 - $50,730) = $54,080,
  which rounds to the nearest $100 to give $54,100, the called
  price;
* the text states "$54,100" and the target hour "21:00 WIB 5 Dec";
* the text is 1-280 characters, a single line, no leading/trailing
  whitespace, no byte-order mark, no control characters and no
  zero-width characters.

Deterministic: standard library only, no network, no randomness,
no clock.  Writes the line as UTF-8 to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``./output``), reads it
back and verifies the bytes are identical.
"""

import os
import sys

HIGH_FLUSH = 59500
LOW_FLUSH = 50730
RETRACEMENT = 0.382
PRICE = 54100

LINE = (
    "BTC/USD $54,100 at 21:00 WIB 5 Dec. The 3 Dec flush from "
    "$59,500 to $50,730 stopped near $50,700 and bounced to ~$53k, "
    "holding above on-chain realized price $52,884; a 38.2% "
    "retracement of the drop lands at $54,100, short of $55,500 "
    "resistance. A close below $52,884 voids it."
)

CALL_PREFIX = "BTC/USD $54,100 at 21:00 WIB 5 Dec. "

ZERO_WIDTH = ("\u200b", "\u200c", "\u200d")


def validate(text):
    """Raise ValueError unless every gate condition holds."""
    derived = round(
        (LOW_FLUSH + RETRACEMENT * (HIGH_FLUSH - LOW_FLUSH)) / 100
    ) * 100
    if derived != PRICE:
        raise ValueError(
            "derivation mismatch: derived price %d != %d" % (derived, PRICE)
        )
    if "$54,100" not in text:
        raise ValueError("text does not state $54,100")
    if not text.startswith(CALL_PREFIX):
        raise ValueError("text does not open with the canonical call prefix")
    if "21:00 WIB 5 Dec" not in text:
        raise ValueError("text does not state the target hour 21:00 WIB 5 Dec")
    if text.startswith("\ufeff"):
        raise ValueError("text starts with a byte-order mark")
    if not 1 <= len(text) <= 280:
        raise ValueError("length %d outside 1-280 characters" % len(text))
    if text != text.strip():
        raise ValueError("leading or trailing whitespace")
    if not text.strip():
        raise ValueError("text is only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("text is not a single line")
    if "\u2028" in text or "\u2029" in text:
        raise ValueError("text contains a line/paragraph separator")
    if "\u0085" in text:
        raise ValueError("text contains U+0085")
    if any(ch in text for ch in ZERO_WIDTH):
        raise ValueError("text contains a zero-width character")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("text contains a control character")


def main():
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise SystemExit("round-trip verification failed: bytes differ")
    print(
        "wrote %s: %d characters, %d bytes UTF-8, single line"
        % (path, len(LINE), len(data))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
