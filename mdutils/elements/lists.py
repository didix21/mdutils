# Python
#
# This module implements the lists of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Lists.

An item is a Markdown string, an inline element or any other value. A Python list among the items is a nested
list, under the item before it.

Two lists of the same kind in a row are a single list in Markdown, so put something between them.
"""

from abc import abstractmethod
from collections.abc import Iterable

from mdutils.elements._values import check_value, render_value
from mdutils.elements.context import RenderContext
from mdutils.elements.core import Block

__all__ = ["BulletList", "NumberedList", "TaskList"]


class _List(Block):
    """Base class of the lists. A subclass says which marker an item gets."""

    def __init__(self, items: Iterable[object]) -> None:
        self.items = self._read(items)

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.items!r})"

    def _read(self, items: Iterable[object]) -> list[object]:
        """Copy the items, so that iterators work and later changes to the list don't affect the element."""
        if isinstance(items, str):
            raise TypeError("The items must be a list, not a string")
        copy: list[object] = []
        for item in items:
            if isinstance(item, list):
                if not copy or isinstance(copy[-1], list):
                    raise ValueError("A nested list needs an item before it")
                copy.append(self._read(item))
            else:
                self._check(item)
                copy.append(item)
        return copy

    def _check(self, item: object) -> None:
        if isinstance(item, tuple):
            raise TypeError("Use a list, not a tuple, for a nested list")
        check_value(item)

    def _text(self, item: object, ctx: RenderContext) -> str:
        return render_value(item, ctx)

    @abstractmethod
    def _marker(self, index: int, nested: bool) -> str:
        """Return the marker of the item at ``index``, without the space after it."""

    def render(self, ctx: RenderContext) -> str:
        return "\n".join(self._lines(self.items, ctx, nested=False))

    def _lines(self, items: list[object], ctx: RenderContext, nested: bool) -> Iterable[str]:
        index = 0
        indent = ""
        for item in items:
            if isinstance(item, list):
                lines = self._lines(item, ctx, nested=True)
            else:
                marker = self._marker(index, nested)
                index += 1
                indent = " " * (len(marker) + 1)
                first, *lines = self._text(item, ctx).strip("\n").split("\n")
                yield f"{marker} {first}".rstrip()
            for line in lines:
                yield indent + line if line else ""


class BulletList(_List):
    """A bullet list.

    >>> from mdutils.elements import Bold, Document
    >>> with Document() as doc:
    ...     block = BulletList(["one", ["nested", Bold("bold")], 2])
    >>> print(doc)
    - one
      - nested
      - **bold**
    - 2
    """

    def _marker(self, index: int, nested: bool) -> str:
        return "-"


class NumberedList(_List):
    """A numbered list. ``start`` is the number of the first item; nested lists start at 1.

    >>> from mdutils.elements import Document
    >>> with Document() as doc:
    ...     block = NumberedList(["Install", ["Download", "Unpack"], "Run"])
    >>> print(doc)
    1. Install
       1. Download
       2. Unpack
    2. Run
    """

    def __init__(self, items: Iterable[object], *, start: int = 1) -> None:
        super().__init__(items)
        if start < 0:
            raise ValueError("A numbered list can't start at a negative number")
        self.start = start

    def _marker(self, index: int, nested: bool) -> str:
        return f"{index + (1 if nested else self.start)}."


class TaskList(_List):
    """A list of tasks with a checkbox (GitHub Flavored Markdown).

    Each item is a ``(text, done)`` tuple, or only the text for a task that isn't done.

    >>> from mdutils.elements import Document
    >>> with Document() as doc:
    ...     block = TaskList([("Build", True), "Test", [("unit", True), ("end to end", False)]])
    >>> print(doc)
    - [x] Build
    - [ ] Test
      - [x] unit
      - [ ] end to end
    """

    def _check(self, item: object) -> None:
        if isinstance(item, tuple):
            if len(item) != 2 or not isinstance(item[1], bool):
                raise TypeError("A task must be a (text, done) tuple, where done is True or False")
            item = item[0]
        check_value(item)

    def _text(self, item: object, ctx: RenderContext) -> str:
        text, done = item if isinstance(item, tuple) else (item, False)
        return f"[{'x' if done else ' '}] {render_value(text, ctx)}"

    def _marker(self, index: int, nested: bool) -> str:
        return "-"
