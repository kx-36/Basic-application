# Bitwise operations in Python

Why does `0x96 >> 1` sometimes look like 75 and sometimes like −53? This terminal example shows the same bits as an unsigned integer and a signed two’s-complement integer. It uses only the Python standard library.

[中文说明](#中文说明) · [Source](bitview.py) · [Tests](test_bitview.py) · [Heading counters for local Markdown previews](CSS-code/Markdown%20Edit.css)

## Run it

From a checkout with Python 3.9 or newer, run a sample or give the operands explicitly.

```sh
python3 bitview.py
python3 bitview.py 0x96 0b00111100 --width 8 --shift 1
```

Both commands display the same table.

```text
Operation            Bits  Unsigned  Signed
a               1001 0110       150    -106
b               0011 1100        60      60
a & b           0001 0100        20      20
a | b           1011 1110       190     -66
a ^ b           1010 1010       170     -86
~a              0110 1001       105     105
a << 1          0010 1100        44      44
a >> 1 logical  0100 1011        75      75
a >> 1 signed   1100 1011       203     -53
```

The high bit of `1001 0110` is set. As a signed 8-bit integer the value is `150 − 256 = −106`. Shifting the unsigned value inserts a zero. Shifting the signed value copies its sign bit. Python integers have no fixed width, so the example explicitly masks outputs to the chosen width.

- `&` keeps shared bits, `|` combines bits, `^` keeps differences and `~` flips the chosen bits.
- Use decimal, binary (`0b`), octal (`0o`) or hexadecimal (`0x`) operands. Choose a width of 4, 8, 16, 32 or 64. The shift can be zero through that width.
- An operand must fit either the signed or unsigned range. At 8 bits that means −128 through 255. Larger values are rejected instead of silently wrapped.

## Use the table in Python

```python
from bitview import table

rows = {row.operation: row for row in table(-106, 60)}
assert rows["a >> 1 logical"].unsigned == 75
assert rows["a >> 1 signed"].signed == -53
```

Run `python3 -m unittest discover -v` to exercise all 256 pairs of four-bit values, sign boundaries, invalid inputs and both command names. The original [bit operation](bit%20operation) path also starts the example.

## 中文说明

用 `python3 bitview.py -106 60` 查看按位与、或、异或、取反和移位。最右两列是同一段二进制位的无符号和有符号解释。

以八位的 `1001 0110` 为例，按无符号数读是 150，按补码读是 −106。逻辑右移补 0，得到 75。算术右移补符号位 1，得到 −53。试试 `python3 bitview.py 0x96 60 --width 16`，看看增加位宽后两种右移为什么又得到相同的值。

仓库还保留了用于本地 Markdown 预览的标题编号样式。运行 Python 示例不需要加载 CSS。
