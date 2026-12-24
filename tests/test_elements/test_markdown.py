from pathlib import Path

import pytest

from mdutils import MdUtils
from mdutils.elements import Document, Item, Markdown, NumberedList, Paragraph, Quote, Section, TableOfContents


def render(text, title=None):
    with Document(title=title) as doc:
        Markdown(text)
    return str(doc)


def contents(text):
    with Document() as doc:
        TableOfContents()
        Markdown(text)
    return str(doc).partition("\n\n")[0]


def test_headings_are_in_the_table_of_contents():
    assert contents("# A\n\n```\n# comment\n```\n\nB\n---") == "- [A](#a)\n  - [B](#b)"


def test_repeated_titles_get_their_own_anchor():
    with Document() as doc:
        TableOfContents()
        Section("Setup")
        Markdown("# Setup")
        Section("Setup")
    assert str(doc).startswith("- [Setup](#setup)\n- [Setup](#setup-1)\n- [Setup](#setup-2)\n")


def test_text_without_room_to_move_does_not_change():
    text = "Title\n=====\n\n* a\n+ b\n\n\n\n## B ##\ntext  \nmore"
    assert render(text) == text


def test_headings_go_under_the_open_section():
    with Document(title="T") as doc, Section("S"):
        Markdown("# A #\n\nB\nC\n---\n\n   ## D")
    assert str(doc) == "# T\n\n## S\n\n### A #\n\n#### B C\n\n   #### D"


def test_headings_that_are_already_deeper_keep_their_level():
    assert render("### A\n\n# B", title="T") == "# T\n\n#### A\n\n## B"
    assert render("### A", title="T") == "# T\n\n### A"


def test_underlined_headings_move():
    assert render("A\nB\n===\n\nC\n---", title="T") == "# T\n\nA\nB\n---\n\n### C"


def test_marks_at_the_end_of_an_underlined_title_are_kept(to_html):
    assert "<h3>C #</h3>" in to_html(render("A\n===\n\nC #\n---", title="T"))


def test_levels_stop_at_6():
    assert render("# A\n\n###### B", title="T") == "# T\n\n## A\n\n###### B"


def test_reference_links_are_not_links_in_the_table_of_contents():
    text = "# [1.0.0] - 2026\n\n# [Old][o]\n\n# [x] y\n\n[1.0.0]: a\n[o]: b"
    assert contents(text) == "- [1.0.0 - 2026](#100---2026)\n- [Old](#old)\n- [[x] y](#x-y)"


def test_heading_without_text_is_not_listed():
    assert contents("#\n\n# A") == "- [A](#a)"


def test_section_without_toc_leaves_out_its_headings():
    with Document() as doc:
        TableOfContents()
        with Section("S", toc=False):
            Markdown("# A")
    assert "](" not in str(doc)


def test_windows_line_endings_and_byte_order_mark():
    assert render("\ufeff# A\r\n\r\ntext\r\n") == "# A\n\ntext"


def test_triple_quoted_text_loses_its_indentation():
    assert (
        render("""
        # A

            code
    """)
        == "# A\n\n    code"
    )


def test_indented_code_at_the_start_is_kept():
    assert render("    # code") == "    # code"


@pytest.mark.parametrize("text", ["", "\n\n"])
def test_empty_text_is_left_out(text):
    with Document() as doc:
        Paragraph("a")
        Markdown(text)
        Paragraph("b")
    assert str(doc) == "a\n\nb"


def test_inside_other_blocks(to_html):
    with Document() as doc:
        with Quote():
            Markdown("a\n\n- b")
        with NumberedList(), Item("One:"):
            Markdown("c\n\n```\nd\n```")
    assert str(doc) == "> a\n>\n> - b\n\n1. One:\n\n   c\n\n   ```\n   d\n   ```"


def test_a_path_is_an_error_that_explains_what_to_do():
    with pytest.raises(TypeError, match="read_text"):
        Markdown(Path("a.md"))


def test_repr_is_short():
    assert len(repr(Markdown("word " * 100))) < 80


def test_mdutils_can_add_it():
    md = MdUtils("report", title="Report")
    md.new_header(2, "Setup")
    md.add(Markdown("# Setup\n\ntext\n\n## Linux"))
    md.new_header(2, "Linux")
    md.new_table_of_contents(depth=3)
    text = md.get_md_text()
    assert "## Setup\n\ntext\n\n### Linux\n" in text
    links = [line.strip("\t* ") for line in text.splitlines() if "](#" in line]
    assert links == ["[Setup](#setup)", "[Setup](#setup-1)", "[Linux](#linux)", "[Linux](#linux-1)"]
