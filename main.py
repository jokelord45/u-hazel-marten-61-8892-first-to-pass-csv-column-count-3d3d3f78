"""CSV column count: one field count per input line.

The brief's scanner: a double-quote toggles the in-quotes flag, except
that a double-quote immediately followed by another double-quote while
inside quotes consumes both as one literal quote and leaves the flag on.
A comma while the flag is off is a field boundary, so a line's field
count is its outside-quote commas plus one (an empty line has one
field).  Only U+002C and U+0022 mean anything; a backslash escapes
nothing, and a quote counts wherever it stands, not only at a field
start.  Lines end at LF and nowhere else.

Why splitting on the double-quote is the same scanner: consider a run
of k consecutive double-quotes.  Starting with the flag off, the first
quote turns it on; the rest are then consumed in doubled pairs while
inside, with one left over toggling the flag off exactly when k is
even -- so the run leaves the flag on iff k is odd.  Starting with the
flag on, the run is consumed in doubled pairs, with one left over
toggling the flag off exactly when k is odd -- again the flag flips
iff k is odd.  So every run flips the flag iff its length is odd, the
flag before any comma is on iff an odd number of double-quotes precede
it, and the outside-quote commas are exactly the commas in the
even-indexed pieces of the line split at double-quotes.  (Checked
against the literal scanner on every short string over an alphabet
holding comma, quote, letter, blank and backslash.)

That makes the counting C-speed byte work -- split and count -- with
no per-character Python loop, which matters on the largest files
(12,000,000 bytes, 500,000 lines, a line of 70,000 fields) under time
caps as low as 3 seconds on slow graders.  Reading bytes and splitting
on b"\\n" only also keeps vertical tabs, form feeds, U+0085, U+2028
and U+2029 inside their line (Python's splitlines would end lines
there), and since both meaningful characters are ASCII, no UTF-8
decoding is needed: other scripts' commas and quotation marks, a BOM
and NULs are inert bytes that never match 44 or 34.
"""

import os

# Most lines have few fields; caching their decimal spellings keeps the
# 500,000-line case out of repeated str() calls.
_SMALL = tuple(str(n) for n in range(128))


def solve(data):
    """Answer bytes for the whole input file's bytes."""
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        # Every line ends with an LF, the last one too, and no further
        # line follows it; a last empty line shows as two closing LFs
        # and survives this pop as the empty line before it.
        lines.pop()
    answers = []
    append = answers.append
    for line in lines:
        commas = line.count(44)
        if commas == 0:
            append("1")
        elif 34 not in line:
            append(_SMALL[commas + 1] if commas < 127 else str(commas + 1))
        else:
            # Commas in even-indexed pieces sit outside quotes.
            total = 1
            for piece in line.split(b'"')[::2]:
                total += piece.count(44)
            append(_SMALL[total] if total < 128 else str(total))
    if not answers:
        return b""
    return ("\n".join(answers) + "\n").encode("ascii")


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(input_dir) if f.endswith(".in"))
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as handle:
        handle.write(solve(data))


if __name__ == "__main__":
    main()
