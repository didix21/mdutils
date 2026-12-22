# Python
#
# This module implements the lists of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Lists.

For items with only text, pass them to the list. An item is a Markdown string, an inline element or any other value, and
a Python list among the items is a nested list of the same kind, under the item before it::

    BulletList(["Backend", ["API", "Worker"], "Frontend"])

For items with blocks, or with another kind of list, use the list and :class:`Item` in a ``with``.

Two lists of the same kind in a row are a single list in Markdown, so put something between them.
"""

import re
from abc import abstractmethod
from collections.abc import Iterable

from mdutils.elements._values import check_value, render_value
from mdutils.elements.context import RenderContext
from mdutils.elements.core import Block, Container, detached
from mdutils.errors import NestingError

__all__ = ["BulletList", "Item", "NumberedList", "TaskList"]

# A list that can go right after a line of text. Markdown needs a blank line before the others: the ones that start
# with an empty item or with a number other than 1.
_FOLLOWS_TEXT = re.compile(r"(?:-|1\.) +\S")


class Item(Container):
    """An item of a list, with blocks under its text.

    ``text`` is a Markdown string, an inline element or any other value. ``done`` is only for items of a
    :class:`TaskList`.

    >>> from mdutils.elements import Bold, CodeBlock, Document
    >>> with Document() as doc:
    ...     with NumberedList():
    ...         with Item("Install it"):
    ...             code = CodeBlock("pip install mdutils")
    ...         last = Item("Import it")
    >>> print(doc)
    1. Install it
    <BLANKLINE>
       ```
       pip install mdutils
       ```
    <BLANKLINE>
    2. Import it

    Each level can be a different kind of list. For example, from a matrix where each row is a name and what goes under
    it:

    >>> matrix = [["Backend", "API", "Worker"], ["Frontend", "Web"], ["Docs"]]
    >>> with Document() as doc:
    ...     with BulletList():
    ...         for name, *children in matrix:
    ...             with Item(Bold(name)):
    ...                 nested = NumberedList(children)
    >>> print(doc)
    - **Backend**
      1. API
      2. Worker
    - **Frontend**
      1. Web
    - **Docs**

    An item created directly in the ``with`` of a list attaches to it. Anywhere else it attaches to nothing and doesn't
    show up until you pass it to a list, as in ``BulletList([Item("a"), Item("b")])``.
    """

    def __init__(self, text: object = "", *, done: bool | None = None) -> None:
        check_value(text)
        self.text = text
        self.done = done

    def __repr__(self) -> str:
        return f"Item({self.text!r})" if self.done is None else f"Item({self.text!r}, done={self.done})"

    def fits_in(self, container: Container) -> bool:
        return isinstance(container, _List)

    @property
    def _is_compact(self) -> bool:
        """Whether the item has only text and lists, which need no blank lines between them."""
        return all(isinstance(child, _List) for child in self.children)

    def render(self, ctx: RenderContext) -> str:
        text = render_value(self.text, ctx).strip("\n")
        if not self._is_compact:
            return "\n\n".join(part for part in (text, ctx.render(self.children)) if part)
        for child in self.children:
            content = ctx.render([child])
            if content:
                separator = "\n" if _FOLLOWS_TEXT.match(content) else "\n\n"
                text = f"{text}{separator}{content}" if text else content
        return text


class _List(Container):
    """Base class of the lists. A subclass says which marker an item gets."""

    def __init__(self, items: Iterable[object] = ()) -> None:
        if isinstance(items, str):
            raise TypeError("The items must be a list, not a string")
        # The open container is for this list, not for the items and nested lists created here.
        with detached():
            parent: Item | None = None
            for value in items:
                if isinstance(value, list):
                    if parent is None:
                        raise ValueError(
                            "A nested list needs an item before it: write ['Parent', ['child 1', 'child 2']], "
                            "not [['Parent', 'child 1', 'child 2']]"
                        )
                    parent.add(type(self)(value))
                    parent = None
                else:
                    parent = self._to_item(value)
                    self.add(parent)

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self._items!r})"

    @property
    def _items(self) -> list[Item]:
        return [child for child in self.children if isinstance(child, Item)]

    def add(self, element: Block) -> None:
        """Add an :class:`Item` at the end of the list.

        Raises:
            NestingError: If the element isn't an item, or is already in a list.
            ValueError: If the item has ``done`` and the list isn't a :class:`TaskList`.
        """
        if not isinstance(element, Item):
            name = type(element).__name__
            raise NestingError(f"A {name} can't be directly inside a {type(self).__name__}: put it in an Item.")
        self._check(element)
        super().add(element)

    def _check(self, item: Item) -> None:
        if item.done is not None:
            raise ValueError(f"Only the items of a TaskList can be done, not the ones of a {type(self).__name__}")

    def _to_item(self, value: object) -> Item:
        if isinstance(value, Item):
            return value
        if isinstance(value, tuple):
            raise TypeError("Use a list, not a tuple, for a nested list")
        return Item(value)

    @abstractmethod
    def _marker(self, index: int) -> str:
        """Return the marker of the item at ``index``, without the space after it."""

    def _content(self, item: Item, ctx: RenderContext) -> str:
        return ctx.render([item])

    def render(self, ctx: RenderContext) -> str:
        items = self._items
        rendered = []
        for index, item in enumerate(items):
            marker = self._marker(index)
            indent = " " * (len(marker) + 1)
            first, *lines = self._content(item, ctx).split("\n")
            rendered.append(
                "\n".join([f"{marker} {first}".rstrip(), *(indent + line if line else "" for line in lines)])
            )
        return ("\n" if all(item._is_compact for item in items) else "\n\n").join(rendered)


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

    def _marker(self, index: int) -> str:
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

    def __init__(self, items: Iterable[object] = (), *, start: int = 1) -> None:
        if start < 0:
            raise ValueError("A numbered list can't start at a negative number")
        self.start = start
        super().__init__(items)

    def _marker(self, index: int) -> str:
        return f"{self.start + index}."


class TaskList(_List):
    """A list of tasks with a checkbox (GitHub Flavored Markdown).

    Each item is a ``(text, done)`` tuple, or only the text for a task that isn't done. In a ``with``, use
    ``Item(text, done=True)``.

    >>> from mdutils.elements import Document
    >>> with Document() as doc:
    ...     block = TaskList([("Build", True), "Test", [("unit", True), ("end to end", False)]])
    >>> print(doc)
    - [x] Build
    - [ ] Test
      - [x] unit
      - [ ] end to end
    """

    def _check(self, item: Item) -> None:
        pass

    def _to_item(self, value: object) -> Item:
        if not isinstance(value, tuple):
            return super()._to_item(value)
        if len(value) != 2 or not isinstance(value[1], bool):
            raise TypeError("A task must be a (text, done) tuple, where done is True or False")
        return Item(value[0], done=value[1])

    def _marker(self, index: int) -> str:
        return "-"

    def _content(self, item: Item, ctx: RenderContext) -> str:
        box = "[x]" if item.done else "[ ]"
        content = super()._content(item, ctx)
        # Without text, the first block can't be in the line of the checkbox.
        separator = "\n\n" if item.text == "" and content else " "
        return f"{box}{separator}{content}"
