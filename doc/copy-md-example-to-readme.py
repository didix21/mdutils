#!/usr/bin/python3
"""Replace the end of README.md with the output of Example_Elements.py."""

from pathlib import Path

DOC = Path(__file__).resolve().parent
README = DOC.parent / "README.md"
TITLE = "# mdutils.elements Example\n"

example = (DOC / "source" / "examples" / "Example_Elements.md").read_text(encoding="utf-8")
# The images are relative to the example, and the README is in another directory.
example = example.replace("../images/", "./doc/source/images/")
readme = README.read_text(encoding="utf-8")
README.write_text(readme[: readme.index(TITLE)] + example, encoding="utf-8", newline="\n")
