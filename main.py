"""Bitcoin closing-price call for 7 December 2026.

Writes one short text to $MAKEFUN_OUTPUT_DIR/entry.txt: one exact
Bitcoin price in USD for the Binance BTC/USDT daily close on
7 December 2026, plus one sentence of concrete reasoning behind it.

Pure stdlib, deterministic, no network, no clock, no randomness.
"""

import os
import re

CALL = (
    "Bitcoin closes 7 December at $41,742. "
    "Monday's US open reprices the 3.7-billion-dollar liquidation flush "
    "and sellers retest Friday's 41,666 flash-crash low, where dip buyers "
    "defend it into the close."
)

# A full dollar price: $ followed by a comma-grouped whole number.
_PRICE_RE = re.compile(r"\$\d{1,3}(?:,\d{3})+(?:\.\d+)?")


def validate_call(text):
    """Check the call holds exactly one $ price and one reasoning sentence."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("call must be non-blank text")
    if not 1 <= len(text) <= 240:
        raise ValueError("call must be 1-240 characters, got %d" % len(text))
    prices = _PRICE_RE.findall(text)
    if len(prices) != 1:
        raise ValueError("call must hold exactly one $ price, got %r" % prices)
    value = float(prices[0].replace("$", "").replace(",", ""))
    if not 1_000 <= value <= 200_000:
        raise ValueError("call price %s is outside a plausible BTC range" % prices[0])
    if any(w in text.lower() for w in ("roughly", "around", "about $", "range")):
        raise ValueError("call must not hedge the price")
    sentences = [s for s in re.split(r"\.\s+", text.strip().rstrip(".")) if s.strip()]
    if len(sentences) != 2:
        raise ValueError("call must be exactly two sentences, got %d" % len(sentences))
    if "7 December" not in sentences[0]:
        raise ValueError("first sentence must name the 7 December close")
    return text


def main():
    text = validate_call(CALL)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    # Round-trip check: what was written is exactly the validated call.
    with open(path, encoding="utf-8") as fh:
        if fh.read() != text + "\n":
            raise SystemExit("round-trip check failed for entry.txt")
    print("wrote %s (%d chars)" % (path, len(text)))


if __name__ == "__main__":
    main()
