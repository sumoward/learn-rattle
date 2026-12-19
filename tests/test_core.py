import os
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from learn_rattle.core import accrued_cents, annual_coupon_cents, price_from_yield, settlement
from learn_rattle.rattle_client import RattleUnavailable, rattle_settlement, settlement as wrapped


class TestSettlement(unittest.TestCase):
    def test_known_values(self):
        # EUR 1,000 face, 3.50% coupon, 90 days accrued, clean EUR 985.00
        r = settlement(100_000, 350, 90, 98_500)
        self.assertEqual(r["annual_coupon_cents"], 3_500)
        self.assertEqual(r["accrued_cents"], 3_500 * 90 // 365)  # 863
        self.assertEqual(r["dirty_price_cents"], 98_500 + 863)

    def test_contract_bounds(self):
        for face, bps, days, clean in [(0, 0, 0, 0), (10**12, 2000, 365, 2 * 10**12),
                                       (123_456, 499, 364, 100_000)]:
            r = settlement(face, bps, days, clean)
            self.assertGreaterEqual(r["accrued_cents"], 0)
            self.assertLessEqual(r["accrued_cents"], r["annual_coupon_cents"])
            self.assertGreaterEqual(r["dirty_price_cents"], clean)

    def test_accrued_monotonic_in_days(self):
        vals = [accrued_cents(100_000, 350, d) for d in range(0, 366, 17)]
        self.assertEqual(vals, sorted(vals))

    def test_rejects_out_of_contract_inputs(self):
        for bad in [(-1, 350, 90, 1), (100_000, 2001, 90, 1),
                    (100_000, 350, 366, 1), (100_000, 350, 90, -1)]:
            with self.assertRaises(ValueError):
                settlement(*bad)

    def test_price_from_yield_par(self):
        self.assertAlmostEqual(price_from_yield(100, 0.05, 10, 0.05), 100.0, places=9)


class TestRattleClient(unittest.TestCase):
    def test_missing_binary_falls_back(self):
        result, engine = wrapped(100_000, 350, 90, 98_500, binary="/nonexistent/bin")
        self.assertEqual(engine, "python-fallback")
        self.assertEqual(result["dirty_price_cents"], 99_363)
        with self.assertRaises(RattleUnavailable):
            rattle_settlement(100_000, 350, 90, 98_500, binary="/nonexistent/bin")

    def test_subprocess_protocol_with_stand_in_binary(self):
        # A shell stand-in speaking the documented protocol. This tests the
        # Python side only; it is NOT the Rattle binary (see README status).
        script = ("#!/bin/sh\nread face bps days clean\n"
                  "annual=$((face * bps / 10000))\n"
                  "accrued=$((annual * days / 365))\n"
                  "echo \"$annual $accrued $((clean + accrued))\"\n")
        with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False) as f:
            f.write(script)
            path = f.name
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
        try:
            result, engine = wrapped(100_000, 350, 90, 98_500, binary=path)
            self.assertEqual(engine, "rattle")
            self.assertEqual(result, settlement(100_000, 350, 90, 98_500))
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
