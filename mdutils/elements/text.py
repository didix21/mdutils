# Python
#
# This module implements the text blocks of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Blocks of text."""

import inspect

from mdutils.elements.context import RenderContext
from mdutils.elements.core import Block
from mdutils.elements.inline import InlineContent, InlineElement, render_inline

__all__ = ["Paragraph"]


class Paragraph(Block):
    """A paragraph, from one string or from parts that are joined as they are.

    Strings are Markdown. A single string can be triple-quoted: its indentation and the blank lines around it are
    removed. Pass inline elements as parts when they need the rest of the document to render, because an f-string turns
    them into text before that.

    >>> from mdutils.elements import Bold, Document
    >>> with Document() as doc:
    ...     block = Paragraph("Build ", Bold("passed"), ".")
    >>> print(doc)
    Build **passed**.

    A paragraph is a block: it stands on its own and attaches to the open container. :class:`~mdutils.elements.Text` is
    inline: it escapes data you don't control, and shows up only inside a block. A blank line in the string starts
    another paragraph.

    >>> from mdutils.elements import Code, Link, Text
    >>> with Document() as doc:
    ...     block = Paragraph(f'''
    ...         {Bold('Failed:')} {Text('test_*_slow')} on {Code('master')}.
    ...         See {Link('the log', 'https://ci.example/1')}.
    ...
    ...         Plain strings are **Markdown**, so this is bold too.
    ...     ''')
    >>> print(doc)
    **Failed:** test\\_\\*\\_slow on `master`.
    See [the log](https://ci.example/1).
    <BLANKLINE>
    Plain strings are **Markdown**, so this is bold too.

    In a triple-quoted f-string, a value with several lines can stop the indentation from being removed. Pass it as a
    separate part instead: ``Paragraph("Output: ", value)``.
    """

    def __init__(self, *parts: InlineContent) -> None:
        for part in parts:
            if not isinstance(part, str | InlineElement):
                raise TypeError(f"Paragraph parts must be strings or inline elements, not {type(part).__name__}")
        self.parts = parts

    def __repr__(self) -> str:
        return f"Paragraph({', '.join(map(repr, self.parts))})"

    def render(self, ctx: RenderContext) -> str:
        if len(self.parts) == 1 and isinstance(self.parts[0], str):
            return inspect.cleandoc(self.parts[0])
        return "".join(render_inline(part, ctx) for part in self.parts)
