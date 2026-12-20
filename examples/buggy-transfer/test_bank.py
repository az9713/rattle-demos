"""Usual unit tests. Both versions pass them. No test uses the same account two times."""
import unittest

from bank import transfer, transfer_buggy


class TransferTest(unittest.TestCase):
    def each(self):
        for f in (transfer_buggy, transfer):
            with self.subTest(f.__name__):
                yield f

    def test_moves_money(self):
        for f in self.each():
            b = [100, 20, 5]
            f(b, 0, 1, 30)
            self.assertEqual(b, [70, 50, 5])

    def test_total_is_constant(self):
        for f in self.each():
            b = [100, 20, 5]
            f(b, 2, 0, 5)
            f(b, 0, 1, 105)
            self.assertEqual(sum(b), 125)

    def test_refuses_overdraft(self):
        for f in self.each():
            b = [100, 20]
            with self.assertRaises(ValueError):
                f(b, 1, 0, 21)
            self.assertEqual(b, [100, 20])

    def test_refuses_unknown_account(self):
        for f in self.each():
            with self.assertRaises(IndexError):
                f([100], 0, 1, 1)


if __name__ == "__main__":
    unittest.main()
