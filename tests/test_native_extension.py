"""The extension module's transport queries and envelope contract."""
import json
import unittest

import amath as stage
from amath import _amath_native as extension


class NativeExtensionTests(unittest.TestCase):
    def test_transport_queries(self):
        self.assertEqual(extension.abi_version(), 1)
        self.assertNotEqual(extension.engine_version(), "")

    def test_legacy_envelope_shape(self):
        reply = json.loads(extension.parse_legacy_json("a+b", "."))
        self.assertIs(reply["ok"], True)
        self.assertEqual(reply["abi_version"], 1)
        self.assertEqual(reply["text"], "a+b")
        self.assertIn("legacy_tree", reply)
        self.assertIn("expression", reply["bound"])

    def test_legacy_refusal_envelope(self):
        reply = json.loads(extension.parse_legacy_json("a/", "."))
        self.assertIs(reply["ok"], False)
        self.assertEqual(reply["error"]["category"], "parse_error")
        self.assertIsInstance(reply["error"]["byte_offset"], int)

    def test_unsupported_decimal_is_an_invalid_argument(self):
        reply = json.loads(extension.parse_legacy_json("a", ";"))
        self.assertIs(reply["ok"], False)
        self.assertEqual(reply["error"]["category"], "invalid_argument")

    def test_model_envelope_shape(self):
        reply = json.loads(extension.parse_model_json("a+b", "."))
        self.assertIs(reply["ok"], True)
        self.assertIn("expression", reply["model"])

    def test_pma_envelope_and_refusal_category(self):
        reply = json.loads(extension.parse_pma_json("ustd(1.230, 0.004)", "."))
        self.assertIs(reply["ok"], True)
        refused = json.loads(extension.parse_pma_json("x", "."))
        self.assertIs(refused["ok"], False)
        self.assertEqual(refused["error"]["category"], "no-production")

    def test_python_surface_uses_the_extension(self):
        self.assertIsNotNone(stage._amath_native)


if __name__ == "__main__":
    unittest.main()
