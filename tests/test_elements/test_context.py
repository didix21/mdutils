import time
from dataclasses import dataclass

import pytest

from mdutils.elements import (
    Block,
    Bold,
    Document,
    Image,
    InlineElement,
    Link,
    Paragraph,
    RenderContext,
    Section,
    StateKey,
    Strike,
)

NOTES: StateKey[list[str]] = StateKey("notes", list)
ANCHORS: StateKey[dict[int, str]] = StateKey("anchors", dict)


@dataclass(frozen=True)
class Note(InlineElement):
    text: str

    def __str__(self):
        return f"({self.text})"

    def render(self, ctx):
        notes = ctx.state(NOTES)
        notes.append(self.text)
        return f"[^{len(notes)}]"


class Notes(Block):
    def render(self, ctx):
        return ctx.defer(lambda: "\n".join(f"[^{i}]: {text}" for i, text in enumerate(ctx.state(NOTES), 1)))


@dataclass
class Target(Block):
    name: str

    def render(self, ctx):
        ctx.state(ANCHORS)[id(self)] = self.name
        return f'<a id="{self.name}"></a>'


@dataclass(frozen=True)
class Ref(InlineElement):
    target: Block

    def __str__(self):
        return "?"

    def render(self, ctx):
        return ctx.defer(lambda: f"[see](#{ctx.state(ANCHORS)[id(self.target)]})")


def test_the_context_has_five_public_members():
    assert {name for name in dir(RenderContext) if not name.startswith("_")} == {
        "defer",
        "level",
        "nested",
        "render",
        "state",
    }


def test_footnotes_are_placed_before_the_text_that_uses_them():
    with Document() as doc:
        Notes()
        Paragraph("a", Note("one"))
        Paragraph("b", Note("two"))
    expected = "[^1]: one\n[^2]: two\n\na[^1]\n\nb[^2]"
    assert str(doc) == expected
    assert str(doc) == expected


@pytest.mark.parametrize("position", [0, 1, 2])
def test_an_empty_deferred_block_leaves_no_gap(position):
    doc = Document()
    blocks = [Paragraph("a"), Paragraph("b")]
    blocks[position:position] = [Notes(), Notes()]
    for block in blocks:
        doc.add(block)
    assert str(doc) == "a\n\nb"


@pytest.mark.parametrize("following", ["after", "\nafter"])
def test_empty_deferred_text_that_is_not_a_whole_block_keeps_the_gap_before_it(following):
    class Prefixed(Block):
        def render(self, ctx):
            return ctx.defer(lambda: "") + following

    with Document() as doc:
        Paragraph("before")
        Prefixed()
    assert str(doc) == f"before\n\n{following}"


def test_a_reference_to_a_later_block_works_as_a_part_and_inside_other_inline_elements():
    target = Target("x")
    with Document() as doc:
        Paragraph("Now ", Ref(target), ".")
        Paragraph(Bold(Strike(Ref(target))))
        Paragraph(Link(Note("n"), "u"), Image(Note("m"), "v"))
    doc.add(target)
    assert str(doc) == """Now [see](#x).\n\n**~~[see](#x)~~**\n\n[[^1]](u)![[^2]](v)\n\n<a id="x"></a>"""


def test_deferred_text_can_contain_deferred_text():
    class Outer(Block):
        def render(self, ctx):
            return ctx.defer(lambda: "<" + ctx.defer(lambda: "inner") + ">")

    with Document() as doc:
        Outer()
    assert str(doc) == "<inner>"


def test_deferred_text_that_contains_itself_raises():
    class Loop(Block):
        def render(self, ctx):
            placeholder = ctx.defer(lambda: placeholder)
            return placeholder

    with Document() as doc:
        Loop()
    with pytest.raises(RuntimeError, match="contains itself"):
        str(doc)


def test_state_keys_with_the_same_name_do_not_clash():
    other: StateKey[list[str]] = StateKey("notes", list)

    class Check(Block):
        def render(self, ctx):
            ctx.state(NOTES).append("x")
            return f"{ctx.state(NOTES)} {ctx.state(other)}"

    with Document() as doc:
        Check()
    assert str(doc) == "['x'] []"


class Broken(Block):
    def render(self, ctx):
        raise KeyError("boom")


class BrokenLater(Block):
    def render(self, ctx):
        return ctx.defer(lambda: 1 / 0)  # type: ignore[arg-type, return-value]


@pytest.mark.parametrize(("block", "error"), [(Broken, KeyError), (BrokenLater, ZeroDivisionError)])
def test_errors_say_where_the_element_is(block, error):
    with Document(title="Nightly") as doc:
        Paragraph("fine")
        with Section("Failures"):
            with Section("unit"):
                block()
    path = f'Document "Nightly" › Section "Failures" › Section "unit" › {block.__name__}'
    for _ in range(2):
        with pytest.raises(error) as caught:
            str(doc)
        assert caught.value.__notes__ == [f"While rendering {path}"]


def test_rendering_time_grows_linearly():
    def seconds(count):
        with Document() as doc:
            for i in range(count // 4):
                with Section("s"):
                    Paragraph("text ", Bold("b"))
                    Paragraph("x", Note(str(i)))
                    Notes() if i == 0 else Paragraph("y")
        times = []
        for _ in range(3):
            start = time.perf_counter()
            str(doc)
            times.append(time.perf_counter() - start)
        return min(times)

    # 8 times more elements: about 8 times slower when linear, 64 when quadratic.
    assert seconds(10_000) < 24 * seconds(1_250)
