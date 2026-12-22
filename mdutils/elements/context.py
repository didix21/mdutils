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
from collections.abc import Callable, Iterable
from typing import TYPE_CHECKING, Any, Generic, TypeVar, cast

if TYPE_CHECKING:
    from mdutils.elements.core import Block

__all__ = ["RenderContext", "StateKey"]

T = TypeVar("T")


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
        returns an empty string and the placeholder is a whole block, the block is left out.
        """
        return self._rendering.defer(fill)


class Rendering:
    """Data of one rendering of a document. Private: elements only see :class:`RenderContext`.

    Each rendering has its own, so elements are never changed and one document can render in several threads.
    """

    def __init__(self, root: "Block") -> None:
        self._path: list[Block] = [root]
        self._state: dict[StateKey[Any], Any] = {}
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
        first, *rest = self._placeholder.split(text)
        parts = [first] if first else []
        for index, following in zip(rest[::2], rest[1::2], strict=True):
            value = self._fill(int(index))
            if value:
                parts.append(value)
            elif following.startswith("\n\n") and (not parts or parts[-1].endswith("\n\n")):
                # The placeholder was a whole block and is empty: drop its separator too.
                following = following[2:]
            if following:
                parts.append(following)
        return "".join(parts).strip("\n")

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


def _describe(block: "Block") -> str:
    name = type(block).__name__
    title = getattr(block, "title", None)
    return name if title is None else f'{name} "{title}"'
