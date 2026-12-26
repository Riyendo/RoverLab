import unittest
from pathlib import Path
from benchmark import rows
from engine import Mission, FOOTPRINT, DIRS, safe


class Tests(unittest.TestCase):
    def test_results(self):
        self.assertEqual(
            list(rows()),
            Path(__file__).with_name("results.csv").read_text().splitlines(),
        )

    def test_missions(self):
        for i in range(6):
            with self.subTest(case=i):
                m = Mission(i // 2, bool(i % 2))
                while m.route:
                    q = m.route[0]
                    self.assertIn(q - m.p, DIRS)
                    self.assertTrue(safe(m.grid, q))
                    self.assertFalse(any(m.truth[q + k] for k in FOOTPRINT))
                    m.step()
                    self.assertLess(len(m.track), 2000)
                self.assertGreater(m.coverage, 95)
                self.assertTrue(
                    all(not v or v == 1 + m.truth[p] for p, v in enumerate(m.grid))
                )
                self.assertFalse(m.step())
