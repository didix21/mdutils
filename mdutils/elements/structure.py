# Python
#
# This module implements the blocks that give structure to a document.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Blocks that give structure to a document."""

import re
from dataclasses import dataclass

from mdutils.elements.context import RenderContext
from mdutils.elements.core import Container
from mdutils.elements.inline import InlineContent, render_inline
from mdutils.errors import NestingError

__all__ = ["Section"]

_MAX_LEVEL = 6


@dataclass(eq=False)
class Section(Container):
    """A heading and the content under it. The heading level comes from how deep the section is nested.

    >>> from mdutils.elements import Document, Paragraph
    >>> with Document(title="Report") as doc:
    ...     with Section("Failures"):
    ...         with Section("unit"):
    ...             text = Paragraph("None.")
    >>> print(doc)
    # Report
    <BLANKLINE>
    ## Failures
    <BLANKLINE>
    ### unit
    <BLANKLINE>
    None.
    """

    title: InlineContent

    def render(self, ctx: RenderContext) -> str:
        inner = ctx.nested()
        if inner.level > _MAX_LEVEL:
            raise NestingError(f"Sections can't be nested this deep: Markdown has only {_MAX_LEVEL} heading levels.")
        content = inner.render(self.children)
        return heading(self.title, inner) + (f"\n\n{content}" if content else "")


def heading(title: InlineContent, ctx: RenderContext) -> str:
    """Return ``title`` as a heading of level ``ctx.level``."""
    # A heading is a single line, and Markdown removes "#" characters at the end of it.
    text = re.sub(r"\s*[\r\n]\s*", " ", render_inline(title, ctx).strip())
    text = re.sub(r"(?:^|(?<=[ \t]))#+$", r"\\\g<0>", text)
    return f"{'#' * ctx.level} {text}".rstrip()
