"""The parameters and methods of ``MdUtils`` that will be removed in 3.0.0. They still work, and they warn."""

import warnings

import pytest

from mdutils import MdUtils
from mdutils.elements import Bold

URL = "https://github.com/didix21/mdutils"
MARKER = "##--[m]--##"


@pytest.fixture
def md():
    md = MdUtils("report", title="Report")
    md.file_data_text = MARKER
    return md


@pytest.mark.parametrize(
    ("call", "message"),
    [
        (lambda md: md.new_paragraph("a", bold_italics_code="b"), "bold_italics_code is .*Bold, Italic or Code"),
        (lambda md: md.new_line("a", bold_italics_code="i"), "bold_italics_code is .*Bold, Italic or Code"),
        (lambda md: md.write("a", bold_italics_code="c"), "bold_italics_code is .*Bold, Italic or Code"),
        (lambda md: md.new_inline_link(URL, "a", bold_italics_code="b"), "bold_italics_code is .*Bold"),
        (lambda md: md.new_reference_link(URL, "a", "1", bold_italics_code="b"), "bold_italics_code is .*Bold"),
        (lambda md: md.new_paragraph("a", color="red"), "color is .*no replacement"),
        (lambda md: md.new_line("a", color="red"), "color is .*no replacement"),
        (lambda md: md.write("a", color="red"), "color is .*no replacement"),
        (lambda md: md.create_marker("a"), r"create_marker\(\) is .*mdutils.elements"),
        (lambda md: md.place_text_using_marker("a", MARKER), r"place_text_using_marker\(\) is .*mdutils.elements"),
        (lambda md: md.write("a", marker=MARKER), "marker is .*mdutils.elements"),
        (lambda md: md.new_table(1, 1, ["a"], marker=MARKER), "marker is .*mdutils.elements"),
        (lambda md: md.new_table_array([["a"], ["b"]], marker=MARKER), "marker is .*mdutils.elements"),
        (lambda md: md.new_table_of_contents(marker=MARKER), "marker is .*mdutils.elements"),
        (lambda md: md.new_header(1, "a", add_table_of_contents="y"), "add_table_of_contents='y' is .*True or False"),
        (lambda md: md.new_header(1, "a", add_table_of_contents="n"), "add_table_of_contents='n' is .*True or False"),
    ],
)
def test_it_warns_once_at_the_line_of_the_user(md, call, message):
    with pytest.warns(DeprecationWarning, match=f"^{message}") as caught:
        call(md)
    assert [warning.filename for warning in caught] == [__file__]
    assert "removed in mdutils 3.0.0" in str(caught[0].message)


def test_everything_else_does_not_warn(md):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        md.new_header(1, "a")
        md.new_header(1, "b", add_table_of_contents=False)
        md.new_paragraph("a", align="center", wrap_width=10)
        md.new_line("a", color="black", align="center")
        md.write("a")
        md.new_table(1, 1, ["a"])
        md.new_table_array([["a"], ["b"]])
        md.new_inline_link(URL, str(Bold("a")))
        md.new_reference_link(URL, str(Bold("a")), "1")
        md.new_table_of_contents()


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_booleans_do_the_same_as_y_and_n():
    contents = []
    for yes, no in ((True, False), ("y", "n")):
        md = MdUtils("report")
        md.new_header(1, "a", add_table_of_contents=yes)
        md.new_header(1, "b", add_table_of_contents=no)
        contents.append(md.new_table_of_contents())
    assert contents[0] == contents[1]
    assert "[a](#a)" in contents[0] and "[b]" not in contents[0]


@pytest.mark.parametrize(("code", "style"), [("b", "**{}**"), ("i", "*{}*")])
def test_the_replacement_gives_the_same_text(code, style):
    old, new = MdUtils("report"), MdUtils("report")
    with pytest.warns(DeprecationWarning):
        old.new_paragraph("a", bold_italics_code=code)
    new.new_paragraph(style.format("a"))
    assert old.file_data_text == new.file_data_text
