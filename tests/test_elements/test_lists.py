import pytest

from mdutils.elements import BulletList, Code, Document, NumberedList, Paragraph, Quote, TaskList, Text


def render(block):
    doc = Document()
    doc.add(block)
    return str(doc)


def test_nested_lists():
    items = ["a", ["b", ["c"], "d"], "e"]
    assert render(BulletList(items)) == "- a\n  - b\n    - c\n  - d\n- e"
    assert render(NumberedList(items)) == "1. a\n   1. b\n      1. c\n   2. d\n2. e"
    assert render(TaskList([("a", True), ["b"]])) == "- [x] a\n  - [ ] b"


def test_nesting_is_kept_when_numbers_get_wider(to_html):
    html = to_html(render(NumberedList(["a", "b", ["c"], "d", ["e"]], start=9)))
    assert html.count("<ol") == 3
    assert '<ol start="9">' in html


def test_items_of_several_lines_stay_in_the_item(to_html):
    markdown = render(BulletList(["a\nb\n\nc", "d"]))
    assert markdown == "- a\n  b\n\n  c\n- d"
    assert to_html(markdown).count("<li>") == 2


def test_items_can_be_any_value():
    assert render(BulletList([1, Code("x"), Text("*"), "", None])) == "- 1\n- `x`\n- \\*\n-\n- None"
    assert render(BulletList(str(i) for i in range(2))) == "- 0\n- 1"


def test_an_empty_list_is_left_out():
    with Document() as doc:
        Paragraph("a")
        BulletList([])
        Paragraph("b")
    assert str(doc) == "a\n\nb"


def test_later_changes_to_the_items_do_not_change_the_list():
    items = ["a", ["b"]]
    block = BulletList(items)
    items[1].append("c")
    assert render(block) == "- a\n  - b"


@pytest.mark.parametrize(
    ("build", "error"),
    [
        (lambda: BulletList("abc"), TypeError),
        (lambda: BulletList([["a"]]), ValueError),
        (lambda: BulletList(["a", ["b"], ["c"]]), ValueError),
        (lambda: BulletList(["a", ("b",)]), TypeError),
        (lambda: BulletList([Quote()]), TypeError),
        (lambda: NumberedList(["a"], start=-1), ValueError),
        (lambda: TaskList([("a", "yes")]), TypeError),
        (lambda: TaskList([("a", True, 1)]), TypeError),
    ],
)
def test_wrong_items(build, error):
    with pytest.raises(error):
        build()
