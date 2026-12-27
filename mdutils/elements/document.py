# Python
#
# This module implements the document of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""The document: the outermost container, which renders everything in it."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import get_args

from mdutils.elements.context import FLAVOR, Flavor, RenderContext, Rendering
from mdutils.elements.core import Container
from mdutils.elements.inline import InlineContent
from mdutils.elements.structure import heading

__all__ = ["Document"]


@dataclass(eq=False)
class Document(Container):
    """A Markdown document.

    With a title, the title is the only level 1 heading and sections start at level 2. Without one, sections start at
    level 1.

    ``flavor`` says how alerts are written: ``"github"`` uses GitHub's syntax, and ``"commonmark"`` writes quotes, for
    renderers without alerts. The other elements don't change.

    >>> from mdutils.elements import Paragraph
    >>> with Document(title="Report") as doc:
    ...     text = Paragraph("All good.")
    >>> str(doc)
    '# Report\\n\\nAll good.'
    """

    title: InlineContent | None = None
    flavor: Flavor = field(default="github", kw_only=True)

    def __post_init__(self) -> None:
        if self.flavor not in get_args(Flavor):
            raise ValueError(f"The flavor must be one of {', '.join(get_args(Flavor))}, not {self.flavor!r}")

    def fits_in(self, container: Container) -> bool:
        return False

    def render(self, ctx: RenderContext | None = None) -> str:
        """Return the document as Markdown. Call it without arguments."""
        rendering = Rendering(self, {FLAVOR: self.flavor})
        ctx = RenderContext(rendering)
        if self.title is None:
            return rendering.finish(ctx.render(self.children))
        ctx = ctx.nested()
        title = heading(self, self.title, ctx, toc=False)
        return rendering.finish(f"{title}\n\n{ctx.render(self.children)}")

    def __str__(self) -> str:
        return self.render()

    def write(self, path: str | Path) -> None:
        """Write the document to ``path`` as UTF-8, replacing the file if it exists."""
        text = self.render()  # Before opening the file, so that an error doesn't leave it empty.
        Path(path).write_text(f"{text}\n" if text else "", encoding="utf-8", newline="\n")
