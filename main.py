"""CSV column count: one field count per input line.

The scanner, taken to the letter: a double-quote toggles the in-quotes
flag, except that a double-quote immediately followed by another
double-quote while inside quotes consumes both as one literal quote and
leaves the flag on.  A comma while the flag is off is a field boundary,
so a line's field count is its outside-quote commas plus one (an empty
line has one field).  Only U+002C and U+0022 mean anything; a backslash
escapes nothing.  Lines end at LF and nowhere else, so the file is read
as bytes and split on b"\\n" only -- vertical tabs, form feeds, U+0085,
U+2028 and U+2029 stay part of their line, and because both meaningful
characters are ASCII, no UTF-8 decoding is needed at all.
"""

import os


def count_fields(line):
    """Field count of one line (bytes, without its LF) by the scanner."""
    inside = False
    commas = 0
    i = 0
    n = len(line)
    while i < n:
        byte = line[i]
        if byte == 34:  # double-quote
            if inside and i + 1 < n and line[i + 1] == 34:
                i += 2  # doubled quote inside quotes: literal, flag stays on
                continue
            inside = not inside
        elif byte == 44 and not inside:  # comma outside quotes
            commas += 1
        i += 1
    return commas + 1


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(input_dir) if f.endswith(".in"))
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()  # the trailing LF ends the last line; no line follows it
    answers = [str(count_fields(line)) for line in lines]
    os.makedirs(output_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(output_dir, out_name), "wb") as handle:
        if answers:
            handle.write(("\n".join(answers) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
