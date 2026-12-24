"""Run every Python example of the guide, the README and the agent skill.

The examples of a page run in order and share their names. When the block after a Python example is Markdown, it must be
exactly what the example prints.
"""

import re
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
GUIDE = sorted((ROOT / "doc" / "source" / "guide").glob("*.rst"))
SKILL = ROOT / "skills" / "mdutils"

_RST_BLOCK = re.compile(r"^\.\. code(?:-block)?:: (\w+)\n\n((?:(?: {4}.*)?\n)+)", re.MULTILINE)
_MD_BLOCK = re.compile(r"^(`{3,})(\w+)\n(.*?)^\1$", re.MULTILINE | re.DOTALL)


def rst_blocks(path):
    text = path.read_text(encoding="utf-8") + "\n"
    return [(match[1], textwrap.dedent(match[2]).strip("\n")) for match in _RST_BLOCK.finditer(text)]


def md_blocks(text):
    return [(match[2], match[3].strip("\n")) for match in _MD_BLOCK.finditer(text)]


def readme_blocks():
    # What follows this heading is the output of an example script, which has its own test.
    text = (ROOT / "README.md").read_text(encoding="utf-8").partition("\n# mdutils.elements Example\n")[0]
    return md_blocks(text)


def check(blocks, capsys):
    names = {"__name__": "example"}
    for (language, code), (next_language, output) in zip(blocks, [*blocks[1:], ("", "")], strict=True):
        if language != "python":
            continue
        exec(compile(code, "<example>", "exec"), names)
        printed = capsys.readouterr().out
        if next_language == "markdown":
            assert printed.strip("\n") == output, code


@pytest.mark.filterwarnings("ignore:.*will be removed in mdutils 3.0.0:DeprecationWarning")
@pytest.mark.parametrize("path", GUIDE, ids=lambda path: path.stem)
def test_guide(path, capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # Some examples write files.
    blocks = rst_blocks(path)
    assert any(language == "python" for language, _ in blocks)
    check(blocks, capsys)


def test_readme(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    blocks = readme_blocks()
    assert any(language == "python" for language, _ in blocks)
    check(blocks, capsys)


def test_pypi_readme(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    blocks = rst_blocks(ROOT / "doc" / "source" / "README.rst")
    assert any(language == "python" for language, _ in blocks)
    check(blocks, capsys)


# Deprecation warnings are errors: the skill must not teach what is deprecated.
@pytest.mark.filterwarnings("error::DeprecationWarning")
@pytest.mark.parametrize("path", sorted(SKILL.rglob("*.md")), ids=lambda path: path.stem)
def test_skill(path, capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    blocks = md_blocks(path.read_text(encoding="utf-8"))
    assert any(language == "python" for language, _ in blocks)
    check(blocks, capsys)


def test_skill_can_be_installed():
    # Installers need a name, the same as the directory, and a description. Only the directory of the skill is copied.
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert header
    fields = dict(line.split(": ", 1) for line in header[1].splitlines())
    assert fields["name"] == SKILL.name
    assert 0 < len(fields["description"]) <= 1024
    assert ": " not in fields["description"]  # It would not be valid YAML without quotes.
    for path in SKILL.rglob("*.md"):
        for link in re.findall(r"\]\((?!https?://|#)([^)]+)\)", path.read_text(encoding="utf-8")):
            if "/" in link:
                assert (path.parent / link).resolve().is_relative_to(SKILL.resolve())
                assert (path.parent / link).is_file()
