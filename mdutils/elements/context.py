# Python
#
# This module implements the render context of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""The render context: what an element can use from the rest of the document while it renders.

It is the contract for people who write their own elements, so it is kept small. It is provisional in 2.0.
"""

import re
import secrets
from collections.abc import Callable, Iterable, Mapping
from typing import TYPE_CHECKING, Any, Generic, Literal, TypeVar, cast

if TYPE_CHECKING:
    from mdutils.elements.core import Block

__all__ = ["FLAVOR", "Flavor", "RenderContext", "StateKey"]

T = TypeVar("T")

Flavor = Literal["github", "commonmark"]
"""Markdown flavor of a document. It only changes :class:`~mdutils.elements.Alert`.

``"github"`` uses GitHub's syntax for alerts, and ``"commonmark"`` writes a quote that starts with the kind in bold. The
other elements are the same in both: tables, strikethrough and tasks still use GitHub Flavored Markdown.
"""

# The Markdown that starts a line inside quotes and list items.
_LINE_PREFIX = re.compile(r"(?:[ \t>]|[-*+](?=[ \t])|\d{1,9}[.)](?=[ \t]))*")


class StateKey(Generic[T]):
    """Key of a value that elements share while a document renders.

    Define it once, as a module constant, and read it with :meth:`RenderContext.state`. Two keys are never equal, even
    with the same name, so elements from different packages can't clash.

    Args:
        name: Name shown when debugging.
        default: Called without arguments to create the value, once per rendering.

    Example:
        >>> FOOTNOTES: StateKey[list[str]] = StateKey("footnotes", list)
        >>> FOOTNOTES
        StateKey('footnotes')
    """

    def __init__(self, name: str, default: Callable[[], T]) -> None:
        self.name = name
        self.default = default

    def __repr__(self) -> str:
        return f"StateKey({self.name!r})"


FLAVOR: StateKey[Flavor] = StateKey("flavor", lambda: "github")
"""The ``flavor`` of the document. Read it with ``ctx.state(FLAVOR)``."""


class RenderContext:
    """What an element can use from the rest of the document while it renders.

    Elements receive it in ``render(ctx)``; they never create one.
    """

    __slots__ = ("_level", "_rendering")

    def __init__(self, rendering: "Rendering", level: int = 0) -> None:
        self._rendering = rendering
        self._level = level

    @property
    def level(self) -> int:
        """Heading level of the open section: 0 at the top, 1 under the document title."""
        return self._level

    def nested(self) -> "RenderContext":
        """Return the same context, one heading level deeper."""
        return RenderContext(self._rendering, self._level + 1)

    def render(self, children: "Iterable[Block]") -> str:
        """Render ``children`` in order, with one blank line between them. Empty ones are left out."""
        rendered = (self._rendering.render_block(child, self) for child in children)
        return "\n\n".join(text for text in rendered if text)

    def state(self, key: StateKey[T]) -> T:
        """Return the value of ``key`` for this rendering, created from its default the first time."""
        return self._rendering.state(key)

    def defer(self, fill: Callable[[], str]) -> str:
        """Return a placeholder for text that needs the whole document, such as a table of contents.

        ``fill`` is called after every element has rendered, and its result takes the place of the placeholder. If it
        returns an empty string and the placeholder is a whole block, the block is left out. Inside a quote or a list
        item, every line of the text gets the same quote marks or indentation as the placeholder.
        """
        return self._rendering.defer(fill)


class Rendering:
    """Data of one rendering of a document. Private: elements only see :class:`RenderContext`.

    Each rendering has its own, so elements are never changed and one document can render in several threads.
    """

    def __init__(self, root: "Block", state: Mapping[StateKey[Any], Any]) -> None:
        self._path: list[Block] = [root]
        self._state: dict[StateKey[Any], Any] = dict(state)
        self._deferred: list[tuple[Callable[[], str], tuple[Block, ...]]] = []
        self._filled: dict[int, str] = {}
        self._filling: set[int] = set()
        self._noted: Exception | None = None
        # The random number makes sure that no text in the document can look like a placeholder. Only digits, so that
        # changing the case or escaping the text around a placeholder doesn't break it.
        self._nonce = secrets.randbits(64)
        self._placeholder = re.compile(rf"\x00{self._nonce}:(\d+)\x00")

    def render_block(self, block: "Block", ctx: RenderContext) -> str:
        self._path.append(block)
        try:
            return block.render(ctx).strip("\n")
        except Exception as error:
            self._add_path(error, self._path)
            raise
        finally:
            self._path.pop()

    def state(self, key: StateKey[T]) -> T:
        if key not in self._state:
            self._state[key] = key.default()
        return cast(T, self._state[key])

    def defer(self, fill: Callable[[], str]) -> str:
        self._deferred.append((fill, tuple(self._path)))
        return f"\x00{self._nonce}:{len(self._deferred) - 1}\x00"

    def finish(self, text: str) -> str:
        """Fill the placeholders in ``text``, in a single pass over it."""
        # The final newline, stripped below, makes the last line end like any other.
        first, *rest = self._placeholder.split(f"{text}\n")
        output = _Output(first)
        # After the first text, ``split`` alternates the index of a placeholder and the text that follows it.
        for index, following in zip(rest[::2], rest[1::2], strict=True):
            value = self._fill(int(index))
            if value:
                output.add_value(value)
            else:
                following = output.close_gap(following)
            output.add(following)
        return str(output).strip("\n")

    def _fill(self, index: int) -> str:
        if index in self._filled:
            return self._filled[index]
        fill, path = self._deferred[index]
        try:
            if index in self._filling:
                raise RuntimeError("Deferred text contains itself")
            self._filling.add(index)
            # The text can contain other placeholders, for example a footnote with a cross-reference.
            self._filled[index] = self.finish(fill())
        except Exception as error:
            self._add_path(error, path)
            raise
        return self._filled[index]

    def _add_path(self, error: Exception, path: "Iterable[Block]") -> None:
        # The error goes through every open container. Only the innermost one, which comes first, has the full path.
        if error is not self._noted:
            self._noted = error
            error.add_note("While rendering " + " › ".join(map(_describe, path)))


class _Output:
    """Text of a document while its placeholders are filled, from start to end.

    It keeps the last line apart, so that filling a placeholder doesn't need to read all the text before it.
    """

    def __init__(self, text: str) -> None:
        self._parts = [text]
        self._line = _last_line("", text)

    def __str__(self) -> str:
        return "".join(self._parts)

    def add(self, text: str) -> None:
        if text:
            self._parts.append(text)
            self._line = _last_line(self._line, text)

    def add_value(self, value: str) -> None:
        """Add the text of a placeholder, inside the same quotes and list items as the placeholder."""
        self.add(_continue_lines(value, _line_prefix(self._line)))

    def close_gap(self, following: str) -> str:
        """Drop the separator of an empty placeholder if it was a whole block, and return what is left to add.

        Blocks are separated by a blank line. An empty block leaves two separators, or one at the start or the end of
        its container, and one of them has to go.
        """
        prefix = _line_prefix(self._line)
        if not self._is_blank_line(prefix):
            return following
        separator = f"\n{prefix.rstrip()}\n{prefix}"
        if following.startswith(separator):
            if self._is_container_start(prefix) or self._parts[-1].endswith(separator):
                return following[len(separator) :]
        elif _is_container_end(following, prefix):
            self._parts[-1] = self._parts[-1].removesuffix(separator)
        return following

    def _is_blank_line(self, prefix: str) -> bool:
        """Whether the last line only has quote marks and indentation, without text or list markers."""
        return self._line == prefix and not prefix.strip(" \t>")

    def _is_container_start(self, prefix: str) -> bool:
        """Whether nothing comes before the last line in its document or quote."""
        return self._parts == [prefix] or self._parts[-1].endswith(f"\n\n{prefix}")


def _is_container_end(following: str, prefix: str) -> bool:
    """Whether ``following`` starts a new line, outside the quotes and list items of ``prefix``."""
    return following.startswith("\n") and not following.startswith(f"\n{prefix}")


def _line_prefix(line: str) -> str:
    """Return the quote marks, list markers and indentation that ``line`` starts with."""
    # The pattern also matches an empty string, so there is always a match.
    return cast(re.Match[str], _LINE_PREFIX.match(line)).group()


def _last_line(line: str, text: str) -> str:
    """Return the last line after adding ``text`` to ``line``."""
    _, newline, last = text.rpartition("\n")
    return last if newline else line + text


def _continue_lines(text: str, prefix: str) -> str:
    """Put every line of ``text`` in the quotes and list items of its first line, which goes after ``prefix``."""
    if not prefix or "\n" not in text:
        return text
    # Quote marks are repeated in every line. List markers aren't: the lines after them are indented.
    prefix = re.sub(r"[^\s>]", " ", prefix)
    first, *others = text.split("\n")
    return "\n".join([first, *(prefix + line if line else prefix.rstrip() for line in others)])


def _describe(block: "Block") -> str:
    name = type(block).__name__
    title = getattr(block, "title", None)
    return name if title is None else f'{name} "{title}"'
