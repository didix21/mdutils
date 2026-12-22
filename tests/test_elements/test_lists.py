import pytest

from mdutils.elements import (
    Block,
    BulletList,
    Code,
    CodeBlock,
    Document,
    Item,
    NumberedList,
    Paragraph,
    Quote,
    TaskList,
    Text,
)
from mdutils.errors import NestingError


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


def test_items_with_blocks(to_html):
    with Document() as doc:
        with NumberedList(start=9):
            with Item("Install"):
                Paragraph("You need pip.")
                CodeBlock("pip install x\n\n# done")
            Item("Run")
    assert str(doc) == ("9. Install\n\n   You need pip.\n\n   ```\n   pip install x\n\n   # done\n   ```\n\n10. Run")
    html = to_html(str(doc))
    assert html.count("<ol") == 1 and html.count("<li>") == 2
    assert "<code>pip install x\n\n# done\n</code>" in html


def test_items_with_only_lists_are_compact_and_can_mix_kinds(to_html):
    with Document() as doc:
        with BulletList():
            with Item("a"):
                NumberedList(["b", ["c"]])
                TaskList([("d", True)])
            Item("e")
    assert str(doc) == "- a\n  1. b\n     1. c\n  - [x] d\n- e"
    html = to_html(str(doc))
    assert (html.count("<ul>"), html.count("<ol>"), html.count("<li>")) == (2, 2, 5)


@pytest.mark.parametrize("nested", [lambda: NumberedList(["x"], start=3), lambda: BulletList(["", "x"])])
def test_lists_that_cannot_follow_text_get_a_blank_line(nested, to_html):
    with Document() as doc:
        with BulletList():
            with Item("a"):
                nested()
    html = to_html(str(doc))
    assert html.count("<ul>") + html.count("<ol") == 2
    assert "<h2>" not in html


def test_task_items():
    with Document() as doc:
        with TaskList():
            Item("a")
            Item("b", done=False)
            with Item("c", done=True):
                with Quote():
                    Paragraph("q")
    assert str(doc) == "- [ ] a\n\n- [ ] b\n\n- [x] c\n\n  > q"


def test_an_item_without_text_starts_with_its_first_block(to_html):
    def build(kind):
        with Document() as doc:
            with kind():
                with Item():
                    CodeBlock("x")
        return str(doc)

    assert build(BulletList) == "- ```\n  x\n  ```"
    assert "<pre>" in to_html(build(BulletList))
    assert "<pre>" in to_html(build(TaskList))


def test_an_array_of_items_mixed_with_text():
    def item(name):
        with Item(name) as built:
            Paragraph("text")
        return built

    with Document() as doc:
        items = [item(name) for name in "ab"]
        BulletList(["start", *items, "end", ["nested", Item("c")]])
    assert str(doc) == "- start\n\n- a\n\n  text\n\n- b\n\n  text\n\n- end\n  - nested\n  - c"


def test_an_array_of_items_inside_another_item():
    with Document() as doc:
        with BulletList():
            with Item("a"):
                NumberedList(Item(name) for name in "bc")
    assert str(doc) == "- a\n  1. b\n  2. c"


def test_items_are_added_after_the_ones_passed_to_the_list():
    with Document() as doc:
        with BulletList(["a"]) as block:
            Item("b")
        block.add(Item("c"))
    assert str(doc) == str(doc) == "- a\n- b\n- c"


def test_an_item_outside_a_list_is_not_attached():
    with Document() as doc:
        item = Item("a")
    assert str(doc) == ""
    with pytest.raises(NestingError, match="directly inside a Document"):
        doc.add(item)


def test_only_items_go_directly_in_a_list():
    with pytest.raises(NestingError, match="put it in an Item"), BulletList():
        Paragraph("a")
    with pytest.raises(NestingError, match="put it in an Item"), BulletList():
        BulletList(["a"])


def test_an_item_is_in_one_list_and_done_is_for_tasks():
    item = Item("a")
    BulletList([item])
    with pytest.raises(NestingError, match="already in a BulletList"):
        NumberedList([item])
    with pytest.raises(ValueError, match="Only the items of a TaskList"):
        BulletList([Item("a", done=True)])
    with pytest.raises(TypeError, match="Paragraph is a block"):
        Item(Paragraph("a"))


def test_a_matrix_is_rejected_with_an_example():
    with pytest.raises(ValueError, match=r"write \['Parent', \['child 1', 'child 2'\]\]"):
        BulletList([["Backend", "API"], ["Frontend", "Web"]])


def test_errors_inside_items_say_where_they_are():
    class Broken(Block):
        def render(self, ctx):
            raise KeyError

    with Document() as doc:
        with BulletList():
            with Item("a"):
                Broken()
    with pytest.raises(KeyError) as caught:
        str(doc)
    assert caught.value.__notes__ == ["While rendering Document › BulletList › Item › Broken"]
