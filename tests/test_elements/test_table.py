import pytest

from mdutils import Align
from mdutils.elements import Code, Document, Paragraph, Table, Text


def render(block):
    doc = Document()
    doc.add(block)
    return str(doc)


def test_table():
    assert render(Table(["a", "b"], [[1, None], ["x"]])) == "| a | b |\n| --- | --- |\n| 1 | None |\n| x |  |"
    assert render(Table(["a"])) == "| a |\n| --- |"


@pytest.mark.parametrize("align", ["Right", Align.RIGHT, ["right", "right"], [Align.RIGHT, "RIGHT"]])
def test_align(align):
    assert render(Table(["a", "b"], align=align)).splitlines()[1] == "| ---: | ---: |"


def test_align_can_leave_columns_out():
    table = Table(["a", "b", "c"], align=["left", None, "center"])
    assert render(table).splitlines()[1] == "| :--- | --- | :---: |"


@pytest.mark.parametrize("cell", ["a|b", r"a\|b", Text("a|b"), Code("a|b"), Text("x\ny"), "x\r\ny"])
def test_cells_stay_in_their_place(cell, to_html):
    html = to_html(render(Table(["h", "i"], [[cell, "end"]])))
    assert html.count("<td>") == 2
    assert "<td>end</td>" in html
    assert "a|b" in html or "x<br>y" in html.replace("<br />", "<br>")


def test_rows_can_be_iterators_and_render_twice():
    doc = Document()
    doc.add(Table(iter("ab"), ((i, i) for i in range(2))))
    assert str(doc) == str(doc) == "| a | b |\n| --- | --- |\n| 0 | 0 |\n| 1 | 1 |"


@pytest.mark.parametrize(
    ("build", "error", "message"),
    [
        (lambda: Table([]), ValueError, "one column"),
        (lambda: Table(["a"], [["b"], ["c", "d"]]), ValueError, "Row 2 has 2 cells"),
        (lambda: Table(["a"], ["b"]), TypeError, "list of cells"),
        (lambda: Table("ab"), TypeError, "list of cells"),
        (lambda: Table(["a"], align="middle"), ValueError, "middle"),
        (lambda: Table(["a"], align=["left", "left"]), ValueError, "2 alignments"),
        (lambda: Table(["a"], [[Paragraph("x")]]), TypeError, "Paragraph is a block"),
    ],
)
def test_wrong_arguments(build, error, message):
    with pytest.raises(error, match=message):
        build()
