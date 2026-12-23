"""``MdUtils.add()``: elements of ``mdutils.elements`` in a document made with ``MdUtils``."""

import pytest

from mdutils import MdUtils
from mdutils.elements import (
    Bold,
    BulletList,
    Document,
    Item,
    Link,
    Paragraph,
    Section,
    Table,
    TableOfContents,
    Text,
    detached,
)
from mdutils.errors import NestingError


def section(title, *children, **options):
    with Section(title, **options) as block:
        for child in children:
            Paragraph(child)
    return block


def test_old_and_new_calls_in_one_document(to_html):
    md = MdUtils("report", title="Report")
    md.new_header(2, "Intro")
    md.new_paragraph("Old paragraph.")
    table = md.add(Table(["Suite", "Failed"], [["unit", 0]]))
    md.new_line("Old line.")
    md.add(BulletList(["a", ["b"]]))
    md.new_paragraph("Old again.")
    md.new_header(2, "Old header")
    md.add(Paragraph("Last."))

    assert table == "| Suite | Failed |\n| --- | --- |\n| unit | 0 |"
    html = to_html(md.get_md_text())
    for expected in (
        "<h2>Intro</h2>\n<p>Old paragraph.</p>\n<table>",
        "<td>0</td>\n</tr>\n</tbody>\n</table>\n<p>Old line.</p>\n<ul>\n<li>a\n<ul>\n<li>b</li>",
        "</ul>\n<p>Old again.</p>\n<h2>Old header</h2>\n<p>Last.</p>",
    ):
        assert expected in html


@pytest.mark.parametrize("add_old", [lambda md: md.new_line("x"), lambda md: md.new_list(["x"])])
def test_what_comes_after_an_element_is_not_part_of_it(add_old, to_html):
    md = MdUtils("report")
    md.add(Table(["a"], [["b"]]))
    add_old(md)
    assert "x" not in to_html(md.get_md_text()).partition("</table>")[0]


def test_the_table_of_contents_has_the_sections_of_elements():
    md = MdUtils("report", title="Report")
    md.new_header(2, "Results")
    with Section("Results") as block:
        Section(Link(Bold("unit"), "https://ci.example"))
    md.add(block)
    md.add(section("Hidden", toc=False))
    md.new_header(2, "Results")
    md.new_table_of_contents("Contents", depth=2)
    assert md.table_of_contents.strip().split("\n")[3:] == [
        "* [Results](#results)",
        "* [Results](#results-1)",
        "\t* [**unit**](#unit)",
        "* [Results](#results-2)",
    ]


def test_repeated_titles_get_the_anchors_of_the_whole_document():
    md = MdUtils("report", title="Report")
    md.new_header(2, "Unit")
    for _ in range(2):
        with Section("Tests") as block:
            TableOfContents()
            Section("Unit")
            Section("Report")
        md.add(block)
    text = md.get_md_text()
    assert "[Unit](#unit-1)" in text and "[Report](#report-1)" in text
    assert "[Unit](#unit-2)" in text and "[Report](#report-2)" in text


@pytest.mark.parametrize(
    ("title", "level", "expected"),
    [("", None, "# a\n\n## b"), ("Title", None, "## a\n\n### b"), ("Title", 4, "#### a\n\n##### b")],
)
def test_heading_levels(title, level, expected):
    with Section("a") as block:
        Section("b")
    assert MdUtils("report", title=title).add(block, level) == expected


@pytest.mark.parametrize("level", [0, 7])
def test_wrong_level(level):
    with pytest.raises(ValueError, match="between 1 and 6"):
        MdUtils("report").add(Paragraph("a"), level)


def test_an_element_that_renders_as_nothing_adds_nothing():
    md = MdUtils("report")
    assert md.add(BulletList()) == ""
    assert md.file_data_text == ""


def test_only_blocks_can_be_added():
    md = MdUtils("report")
    for value in ("text", Text("text")):
        with pytest.raises(TypeError, match="Put text in a Paragraph"):
            md.add(value)


def test_elements_that_cannot_be_on_their_own():
    md = MdUtils("report")
    for element in (Document(), Item("a")):
        with pytest.raises(NestingError, match="can't be added on its own"):
            md.add(element)


def test_an_element_in_another_is_not_added():
    md = MdUtils("report")
    with Document(), pytest.raises(NestingError, match="already in a Document"):
        md.add(Paragraph("a"))
    with Document():
        with detached():
            block = Paragraph("a")
        assert md.add(block) == "a"


def test_an_error_leaves_the_document_as_it_was():
    md = MdUtils("report")
    md.new_header(1, "Intro")
    before = md.file_data_text
    with Section("Intro") as block:
        with Section("Unit"):
            Section("Too deep")
    with pytest.raises(NestingError):
        md.add(block, level=5)
    assert md.file_data_text == before
    md.add(section("Unit"))
    with Section("x") as block:
        TableOfContents()
        Section("Intro")
        Section("Unit")
    assert "(#intro-1)\n  - [Unit](#unit-1)" in md.add(block)
