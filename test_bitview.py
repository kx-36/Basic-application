import subprocess
import sys
import unittest
from pathlib import Path

from bitview import table


class ViewTests(unittest.TestCase):
    def test_all_four_bit_pairs(self):
        for a in range(16):
            for b in range(16):
                result = table(a, b, width=4)
                self.assertEqual(
                    [r.unsigned for r in result],
                    [
                        a,
                        b,
                        a & b,
                        a | b,
                        a ^ b,
                        15 - a,
                        (2 * a) % 16,
                        a // 2,
                        a // 2 + (a & 8),
                    ],
                )
                for row in result:
                    self.assertEqual(len(row.bits), 4)
                    self.assertEqual(int(row.bits, 2), row.unsigned)
                    self.assertEqual(row.signed, (row.unsigned + 8) % 16 - 8)

    def test_negative_operand_and_logical_shift(self):
        self.assertEqual(table(-106, 60), table(150, 60))
        *_, logical, arithmetic = table(-106, 60)
        self.assertEqual((logical.bits, logical.signed), ("01001011", 75))
        self.assertEqual((arithmetic.bits, arithmetic.signed), ("11001011", -53))

    def test_boundary_shifts(self):
        for width in (4, 8, 16, 32, 64):
            top = 1 << (width - 1)
            for distance in (0, width):
                rows = table(-top, 2 * top - 1, width=width, shift=distance)
                self.assertEqual(rows[-3].unsigned, top if distance == 0 else 0)
                self.assertEqual(rows[-2].unsigned, top if distance == 0 else 0)
                self.assertEqual(rows[-1].signed, -top if distance == 0 else -1)

    def test_rejects_implicit_overflow(self):
        for args in [(-129, 1), (1, 256), (True, 4), (1.5, 0)]:
            with self.assertRaises(ValueError):
                table(*args)
        for options in [{"width": 0}, {"width": 7}, {"shift": -1}, {"shift": 9}]:
            with self.assertRaises(ValueError):
                table(0, 0, **options)

    def test_cli_and_legacy_path(self):
        def run(name, *args):
            return subprocess.run(
                [sys.executable, str(Path(__file__).with_name(name)), *args],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )

        standard = run("bitview.py", "0x96", "0b00111100")
        self.assertEqual(standard.returncode, 0)
        self.assertIn("1100 1011", standard.stdout)
        self.assertEqual(run("bit operation").stdout, standard.stdout)
        self.assertEqual(run("bitview.py", "256").returncode, 2)
        self.assertEqual(run("bitview.py", "1+1").returncode, 2)


if __name__ == "__main__":
    unittest.main()
