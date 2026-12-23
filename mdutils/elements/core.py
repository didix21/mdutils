# Python
#
# This module implements the base classes of the block elements of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Base classes of the block elements, and how elements attach to the container that is open."""

from abc import ABCMeta, abstractmethod
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from types import TracebackType
from typing import Any, Self, TypeVar

from mdutils.elements.context import RenderContext
from mdutils.errors import NestingError

__all__ = ["Block", "Container", "detached"]

B = TypeVar("B")

# Open containers, innermost last. None means that new elements don't attach (see detached()). The tuple is never
# changed in place, so threads and async tasks can't affect each other.
_open: ContextVar[tuple["Container | None", ...]] = ContextVar("mdutils_open_containers", default=())


class _BlockMeta(ABCMeta):
    """Attach each new block to the open container.

    It happens here, and not in ``Block.__init__``, so that a dataclass or a class with its own ``__init__`` needs no
    ``super().__init__()`` call, and so that a block whose ``__init__`` fails is never attached.
    """

    def __call__(cls: type[B], *args: Any, **kwargs: Any) -> B:
        block: B = type.__call__(cls, *args, **kwargs)
        containers = _open.get()
        container = containers[-1] if containers else None
        if container is not None and isinstance(block, Block) and block.fits_in(container):
            container.add(block)
        return block


class Block(metaclass=_BlockMeta):
    """Base class of every block element.

    A block created inside a ``with`` attaches to the innermost open container. To write your own, subclass it and
    implement :meth:`render`:

    >>> from dataclasses import dataclass
    >>> from mdutils.elements import Document
    >>> @dataclass
    ... class Mermaid(Block):
    ...     diagram: str
    ...
    ...     def render(self, ctx):
    ...         return f"```mermaid\\n{self.diagram}\\n```"
    >>> with Document() as doc:
    ...     diagram = Mermaid("graph LR; A-->B")
    >>> print(doc)
    ```mermaid
    graph LR; A-->B
    ```
    """

    _parent: "Container | None" = None

    @abstractmethod
    def render(self, ctx: RenderContext) -> str:
        """Return the block as Markdown.

        It must not change the block: data for the rest of the document goes in :meth:`RenderContext.state`. Blank
        lines around the block are added by the container.
        """

    def fits_in(self, container: "Container") -> bool:
        """Return whether the block can be directly inside ``container``. By default, it can be in any.

        A block created in a ``with`` where it doesn't fit isn't attached, so that it can be placed later.
        """
        return True


class Container(Block):
    """A block that holds other blocks. Use it in a ``with`` to create blocks inside it.

    By default it renders its children one after the other. Subclasses override :meth:`render` and get the Markdown of
    their children with ``ctx.render(self.children)``.
    """

    _children: list[Block]

    def __new__(cls, *args: Any, **kwargs: Any) -> Self:
        # Not in __init__, so that subclasses don't need to call super().__init__().
        self = super().__new__(cls)
        object.__setattr__(self, "_children", [])
        return self

    def __init__(self) -> None:
        # Without it, a subclass that has no __init__ would ignore its arguments, because of __new__.
        super().__init__()

    @property
    def children(self) -> tuple[Block, ...]:
        """The blocks in this container, in order."""
        return tuple(self._children)

    def add(self, element: Block) -> None:
        """Add ``element`` at the end of this container.

        Raises:
            NestingError: If the element is already in a container, contains this container, or doesn't fit in it.
        """
        name = type(element).__name__
        if not element.fits_in(self):
            raise NestingError(f"This {name} can't be directly inside {_with_article(self)}.")
        if element._parent is not None:
            raise NestingError(
                f"This {name} is already in {_with_article(element._parent)}. An element has one place in a "
                "document: create a new one, for example by calling the function that builds it again."
            )
        ancestor: Container | None = self
        while ancestor is not None:
            if ancestor is element:
                raise NestingError(f"A {name} can't contain itself.")
            ancestor = ancestor._parent
        object.__setattr__(element, "_parent", self)
        self._children.append(element)

    def render(self, ctx: RenderContext) -> str:
        return ctx.render(self.children)

    def __enter__(self) -> Self:
        _open.set((*_open.get(), self))
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        _open.set(_open.get()[:-1])


def _with_article(block: Block) -> str:
    name = type(block).__name__
    return f"{'an' if name[0] in 'AEIOU' else 'a'} {name}"


@contextmanager
def detached() -> Iterator[None]:
    """Create elements without attaching them, to place them later with :meth:`Container.add`.

    >>> from mdutils.elements import Document, Paragraph
    >>> with Document() as doc:
    ...     with detached():
    ...         last = Paragraph("last")
    ...     first = Paragraph("first")
    >>> doc.add(last)
    >>> print(doc)
    first
    <BLANKLINE>
    last
    """
    _open.set((*_open.get(), None))
    try:
        yield
    finally:
        _open.set(_open.get()[:-1])
