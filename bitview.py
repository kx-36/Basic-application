"""Explore fixed-width bitwise operations. Run python3 bitview.py --help."""

import argparse
from typing import NamedTuple


class Row(NamedTuple):
    operation: str
    bits: str
    unsigned: int
    signed: int


def table(a: int, b: int, *, width: int = 8, shift: int = 1) -> list[Row]:
    """Interpret two bit patterns and compare logical with arithmetic right shifts."""
    if type(width) is not int or width not in (4, 8, 16, 32, 64):
        raise ValueError("width must be 4, 8, 16, 32 or 64")
    if type(shift) is not int or not 0 <= shift <= width:
        raise ValueError("shift must be between 0 and the selected width")
    size = 1 << width
    mask, sign = size - 1, size >> 1
    for value in (a, b):
        if type(value) is not int or not -sign <= value <= mask:
            raise ValueError(
                f"operands must be integers from {-sign} to {mask} at {width} bits"
            )

    def signed(pattern: int) -> int:
        return pattern - size if pattern & sign else pattern

    def row(name: str, raw: int) -> Row:
        number = raw & mask
        return Row(name, format(number, f"0{width}b"), number, signed(number))

    a, b = a & mask, b & mask
    return [
        row("a", a),
        row("b", b),
        row("a & b", a & b),
        row("a | b", a | b),
        row("a ^ b", a ^ b),
        row("~a", ~a),
        row(f"a << {shift}", a << shift),
        row(f"a >> {shift} logical", a >> shift),
        row(f"a >> {shift} signed", signed(a) >> shift),
    ]


def _integer(token: str) -> int:
    try:
        if token.lower().lstrip("+-").startswith(("0b", "0x", "0o")):
            return int(token, 0)
        return int(token, 10)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use a decimal, 0b, 0o or 0x integer") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "a", nargs="?", type=_integer, default=0x96, help="first integer"
    )
    parser.add_argument(
        "b", nargs="?", type=_integer, default=0x3C, help="second integer"
    )
    parser.add_argument(
        "--width", type=int, default=8, help="4, 8 (default), 16, 32 or 64 bits"
    )
    parser.add_argument(
        "--shift", type=int, default=1, help="shift distance from 0 to width"
    )
    args = parser.parse_args()
    try:
        rows = table(args.a, args.b, width=args.width, shift=args.shift)
    except ValueError as error:
        parser.error(str(error))
    values = [("Operation", "Bits", "Unsigned", "Signed")]
    for name, bits, unsigned, signed_value in rows:
        grouped = " ".join(bits[i : i + 4] for i in range(0, len(bits), 4))
        values.append((name, grouped, str(unsigned), str(signed_value)))
    widths = [max(map(len, column)) for column in zip(*values)]
    for row in values:
        print(
            "  ".join(
                x.ljust(n) if i == 0 else x.rjust(n)
                for i, (x, n) in enumerate(zip(row, widths))
            )
        )


if __name__ == "__main__":
    main()
