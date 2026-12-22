import json
from pathlib import Path
import unittest

import score_map as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_known_error(self):
        self.assertEqual(model.analyze(self.sample)["needs_review"], ["exposed_ha","map_elements"])

    def test_exact(self):
        self.sample["submission"] = dict(model.reference(self.sample["grid"]),
                                          layout=["legend","scale","title","source"])
        self.assertEqual(model.analyze(self.sample)["score"], 100)

    def test_alignment(self):
        self.sample["grid"]["fire"][0].pop()
        with self.assertRaises(ValueError):
            model.analyze(self.sample)

    def test_spurious_class_and_nan(self):
        self.assertFalse(model.equivalent({"x":0}, {}))
        self.assertFalse(model.equivalent({"x":float("nan")}, {"x":0}))


if __name__ == "__main__":
    unittest.main()
