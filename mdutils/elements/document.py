# Python
#
# This module implements the document of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""The document: the outermost container, which renders everything in it."""

from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from mdutils.elements.context import RenderContext, Rendering
from mdutils.elements.core import Container
from mdutils.elements.inline import InlineContent
from mdutils.elements.structure import heading

__all__ = ["Document"]


@dataclass(eq=False)
class Document(Container):
    """A Markdown document.

    With a title, the title is the only level 1 heading and sections start at level 2. Without one, sections start at
    level 1.

    >>> from mdutils.elements import Paragraph
    >>> with Document(title="Report") as doc:
    ...     text = Paragraph("All good.")
    >>> str(doc)
    '# Report\\n\\nAll good.'
    """

    _is_root: ClassVar[bool] = True

    title: InlineContent | None = None

    def render(self, ctx: RenderContext | None = None) -> str:
        """Return the document as Markdown. Call it without arguments."""
        rendering = Rendering(self)
        ctx = RenderContext(rendering)
        if self.title is None:
            return rendering.finish(ctx.render(self.children))
        ctx = ctx.nested()
        return rendering.finish(f"{heading(self.title, ctx)}\n\n{ctx.render(self.children)}")

    def __str__(self) -> str:
        return self.render()

    def write(self, path: str | Path) -> None:
        """Write the document to ``path`` as UTF-8, replacing the file if it exists."""
        text = self.render()  # Before opening the file, so that an error doesn't leave it empty.
        Path(path).write_text(f"{text}\n" if text else "", encoding="utf-8", newline="\n")
