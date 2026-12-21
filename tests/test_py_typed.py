import unittest
from pathlib import Path

import mdutils

ROOT = Path(__file__).resolve().parent.parent


class TestPyTyped(unittest.TestCase):
    def test_package_has_pep561_marker(self):
        self.assertTrue((Path(mdutils.__file__).parent / "py.typed").is_file())

    def test_marker_is_included_in_source_distribution(self):
        manifest = (ROOT / "MANIFEST.in").read_text().splitlines()
        self.assertIn("include mdutils/py.typed", manifest)
