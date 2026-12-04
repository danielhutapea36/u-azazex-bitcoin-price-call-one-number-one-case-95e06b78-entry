#!/usr/bin/env python3
"""Entry for make.fun's "Bitcoin Price Call: One Number, One Case".

Writes one short Bitcoin price forecast -- a specific price in US
dollars for 21:00 WIB (14:00 UTC) on 5 December 2026, plus two
sentences of reasoning -- to $MAKEFUN_OUTPUT_DIR/entry.txt (default
./output), validating the output gate first: UTF-8 text, 1-280
characters, not only white space, a single line, no control
characters, no leading or trailing white space, no U+2028/U+2029
line separators, no U+0085 next-line character, no zero-width
characters, no byte order mark.
Deterministic: Python standard library only, no network, no
randomness, no clock. The written file is read back and verified byte
for byte against the validated line. The call itself is also checked
against its derivation: the 38.2% Fibonacci retracement of the flush
from the 3 Dec high to the 3 Dec low, rounded to the nearest $100, must
equal the price the line states, and the line must name the target
hour (21:00 WIB 5 Dec).
"""

import os
import sys

# Market inputs (grounded 4 Dec 2026 ~01:43 UTC / 08:43 WIB, Finnhub
# plus multiple sources): BTC ~$52,940-$53,020; crashed 3 Dec from
# ~$59,500 to a low of ~$50,730, then bounced to ~$53,000; on-chain
# realized price $52,884; reclaiming $55,500 opens upside toward
# $61,300.
HIGH_FLUSH = 59500
LOW_FLUSH = 50730
RETRACEMENT = 0.382
PRICE = 54100

LINE = (
    "BTC/USD $54,100 at 21:00 WIB 5 Dec. "
    "The 3 Dec flush from $59,500 to $50,730 stopped near $50,700 and "
    "bounced to ~$53k, holding above on-chain realized price $52,884; "
    "a 38.2% retracement of the drop lands at $54,100, short of "
    "$55,500 resistance. A close below $52,884 voids it."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Raise ValueError unless text passes the bounty output gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    # The stated price must equal the derivation: the 38.2% retracement
    # of the 3 Dec flush, rounded to the nearest $100.
    derived = round((LOW_FLUSH + RETRACEMENT * (HIGH_FLUSH - LOW_FLUSH)) / 100) * 100
    if derived != PRICE:
        raise ValueError(
            "derived price $%d does not match stated price $%d"
            % (derived, PRICE)
        )
    if text.count("$%s" % format(PRICE, ",")) < 1:
        raise ValueError("entry must state the derived price $%s" % format(PRICE, ","))
    if not text.startswith("BTC/USD $%s at 21:00 WIB 5 Dec. " % format(PRICE, ",")):
        raise ValueError("entry must open with the call in canonical form")
    if "21:00 WIB 5 Dec" not in text:
        raise ValueError("entry must state the target hour (21:00 WIB 5 Dec)")
    if text.startswith("\ufeff"):
        raise ValueError("entry must not start with a byte order mark")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing white space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "\u2028" in text or "\u2029" in text:
        raise ValueError("entry must not contain U+2028 or U+2029")
    if "\u0085" in text:
        raise ValueError("entry must not contain U+0085 (next line)")
    for ch in text:
        if ch in "\u200b\u200c\u200d":
            raise ValueError("entry must not contain zero-width characters")
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            raise ValueError("entry must not contain control characters")


def main():
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.getcwd(), "output"
    )
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise ValueError("entry.txt read-back does not match the validated line")
    print(
        "wrote %s (%d characters, %d bytes)" % (path, len(LINE), len(data))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
