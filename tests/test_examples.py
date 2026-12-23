"""The example scripts of the documentation, compared with their saved output."""

import runpy
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).parents[1] / "doc" / "source" / "examples"


@pytest.mark.filterwarnings("error::DeprecationWarning")
@pytest.mark.parametrize(
    ("script", "output"),
    [("Example_Elements.py", "Example_Elements.md"), ("Example_Python.py", "Example_Markdown.md")],
)
def test_the_saved_output_of_an_example_is_up_to_date(script, output, tmp_path, monkeypatch):
    # The scripts write to the current directory. To update the output, run them in their own.
    monkeypatch.chdir(tmp_path)
    runpy.run_path(str(EXAMPLES / script))
    assert (tmp_path / output).read_text(encoding="utf-8") == (EXAMPLES / output).read_text(encoding="utf-8")


def test_the_readme_ends_with_the_output_of_the_example():
    # To update it, run doc/copy-md-example-to-readme.py.
    readme = (EXAMPLES.parents[2] / "README.md").read_text(encoding="utf-8")
    example = (EXAMPLES / "Example_Elements.md").read_text(encoding="utf-8")
    assert readme.endswith(example.replace("../images/", "./doc/source/images/"))
