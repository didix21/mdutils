import threading
from contextlib import contextmanager
from dataclasses import dataclass
from functools import wraps

import pytest

from mdutils.elements import Block, Container, Document, Paragraph, Section, detached
from mdutils.errors import MdutilsError, NestingError


def test_blocks_attach_to_the_innermost_open_container():
    with Document() as doc:
        first = Paragraph("a")
        with Section("s") as section:
            inner = Paragraph("b")
        last = Paragraph("c")
    assert doc.children == (first, section, last)
    assert section.children == (inner,)


def test_a_block_outside_any_container_attaches_to_nothing():
    paragraph = Paragraph("a")
    doc = Document()
    assert doc.children == ()
    doc.add(paragraph)
    assert str(doc) == "a"


def test_a_container_can_be_opened_again():
    doc = Document()
    with doc:
        Paragraph("a")
    with doc:
        Paragraph("b")
    assert str(doc) == "a\n\nb"


def test_detached_blocks_can_hold_others_and_be_placed_later():
    with Document() as doc:
        with detached():
            with Section("later") as section:
                Paragraph("inside")
        Paragraph("first")
    doc.add(section)
    assert str(doc) == "first\n\n# later\n\ninside"


def test_a_block_has_one_parent():
    with Document() as doc:
        paragraph = Paragraph("a")
    with pytest.raises(NestingError, match="already in a Document"):
        doc.add(paragraph)
    with pytest.raises(NestingError, match="already in a Document"):
        Section("s").add(paragraph)


def test_a_container_cannot_contain_itself():
    outer = Section("outer")
    with outer:
        inner = Section("inner")
    with pytest.raises(NestingError, match="itself"):
        inner.add(outer)
    with pytest.raises(NestingError, match="itself"):
        outer.add(outer)


def test_a_document_is_never_inside_another():
    with Document() as outer:
        with Document() as inner:
            Paragraph("a")
    assert outer.children == ()
    assert str(inner) == "a"
    with pytest.raises(NestingError, match="Document"):
        outer.add(inner)


def test_nesting_error_is_a_value_error():
    assert issubclass(NestingError, MdutilsError) and issubclass(NestingError, ValueError)


def test_the_open_container_is_restored_after_an_exception():
    with Document() as doc:
        with pytest.raises(KeyError):
            with Section("s"):
                raise KeyError
        with pytest.raises(KeyError):
            with detached():
                raise KeyError
        paragraph = Paragraph("after")
    assert doc.children[-1] is paragraph


def test_a_block_whose_init_fails_is_not_attached():
    with Document() as doc:
        with pytest.raises(TypeError):
            Paragraph(42)  # type: ignore[arg-type]
    assert doc.children == ()


def test_threads_do_not_interfere():
    barrier = threading.Barrier(4)
    results = {}

    def build(name):
        with Document() as doc:
            for i in range(20):
                barrier.wait(timeout=10)
                Paragraph(f"{name}{i}")
        results[name] = str(doc)

    threads = [threading.Thread(target=build, args=(name,)) for name in "abcd"]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert results == {name: "\n\n".join(f"{name}{i}" for i in range(20)) for name in "abcd"}


def test_custom_blocks_need_no_change_to_the_core():
    @dataclass(frozen=True)
    class Mermaid(Block):
        diagram: str

        def render(self, ctx):
            return f"```mermaid\n{self.diagram}\n```\n"

    @dataclass
    class Card(Container):
        name: str

        def render(self, ctx):
            return f"<div>\n\n**{self.name}**\n\n{ctx.render(self.children)}\n\n</div>"

    with Document() as doc:
        with Card("c"):
            Mermaid("graph LR")
    assert str(doc) == "<div>\n\n**c**\n\n```mermaid\ngraph LR\n```\n\n</div>"


def test_a_plain_container_renders_its_children():
    with Document() as doc:
        with Container():
            Paragraph("a")
            Paragraph("b")
    assert str(doc) == "a\n\nb"


def test_block_is_abstract():
    with pytest.raises(TypeError):
        Block()  # type: ignore[abstract]


def test_a_function_component_gets_its_level_from_where_it_is_called():
    def report(name):
        with Section(name):
            Paragraph("text")

    with Document(title="T") as doc:
        report("top")
        with Section("group"):
            report("deep")
    assert str(doc) == "# T\n\n## top\n\ntext\n\n## group\n\n### deep\n\ntext"


def test_a_context_manager_component():
    @contextmanager
    def framed(title):
        with Section(title) as section:
            Paragraph("before")
            yield section
            Paragraph("after")

    with Document() as doc:
        with framed("s"):
            Paragraph("content")
    assert str(doc) == "# s\n\nbefore\n\ncontent\n\nafter"


def test_a_decorator_component():
    def section(title):
        def decorate(function):
            @wraps(function)
            def wrapper(*args, **kwargs):
                with Section(title):
                    return function(*args, **kwargs)

            return wrapper

        return decorate

    @section("Failures")
    def failures(count):
        Paragraph(f"{count} failed")
        return count

    with Document() as doc:
        assert failures(3) == 3
    assert str(doc) == "# Failures\n\n3 failed"


def test_a_container_without_init_rejects_arguments():
    class Box(Container):
        pass

    with Document() as doc:
        with pytest.raises(TypeError):
            Box("lost text")
        Box()
    assert len(doc.children) == 1
