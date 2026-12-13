"""parse_model_json through the extension: the legacy model, the explicit
dialect P (`pma`) model, and the refusal classes."""
import json
import unittest
from pathlib import Path

import amath


CASES = json.loads((Path(__file__).parent / "model-cases.json").read_text(encoding="utf-8"))


class ModelParseTests(unittest.TestCase):
    def test_pinned_model_cases_match(self):
        for row in CASES:
            if not row.get("ok", True):
                continue
            with self.subTest(input=row["input"]):
                model = amath.parse_model_json(row["input"], decimal=row.get("decimal", "."))
                self.assertEqual(model, row["model"])

    def test_legacy_refusal_is_a_parse_error(self):
        with self.assertRaises(amath.ParseError) as raised:
            amath.parse_model_json("a/")
        self.assertIsInstance(raised.exception.byte_offset, int)

    def test_pma_model_parses_and_never_falls_back(self):
        model = amath.parse_model_json("ustd(1.230, 0.004)", dialect="pma")
        self.assertIsInstance(model, dict)
        with self.assertRaises(amath.ModelParseError):
            amath.parse_model_json("x^2", dialect="pma")
        with self.assertRaises(ValueError):
            amath.parse_model_json("unit(m)", dialect="pmx")

    def test_argument_validation(self):
        with self.assertRaises(TypeError):
            amath.parse_model_json(1)
        with self.assertRaises(ValueError):
            amath.parse_model_json("x\0y")
        with self.assertRaises(ValueError):
            amath.parse_model_json("x", decimal="bad")
        with self.assertRaises(UnicodeEncodeError):
            amath.parse_model_json("\ud800")


if __name__ == "__main__":
    unittest.main()
