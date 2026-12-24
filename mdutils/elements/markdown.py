# Python
#
# This module implements the element that adds existing Markdown to a document.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Existing Markdown, such as the content of a file."""

import re
import textwrap
from collections.abc import Sequence

from mdutils._shared.anchors import slugify
from mdutils._shared.headings import FoundHeading, find_headings
from mdutils._shared.visible_text import visible_text
from mdutils.elements.context import RenderContext
from mdutils.elements.core import Block
from mdutils.elements.structure import HEADINGS, MAX_LEVEL, USED_ANCHORS, Heading

__all__ = ["Markdown"]

_DEFINITION = re.compile(r" {0,3}\[((?:\\.|[^\[\]\\])+)\]:")
_REFERENCE = re.compile(r"(?<![\\!\]])\[((?:\\.|[^\[\]\\])+)\](?:\[((?:\\.|[^\[\]\\])*)\])?(?![\[(])")


class Markdown(Block):
    """Existing Markdown, such as the content of a file, whose headings are part of the document.

    Tables of contents include its headings, and other sections don't repeat their anchors. The headings go under the
    section that the element is in: the highest one gets the level of a :class:`~mdutils.elements.Section` there, or
    keeps its own if it is already deeper, and the others move with it, down to level 6. The rest of the text doesn't
    change.

    >>> from mdutils.elements import Document, Section, TableOfContents
    >>> with Document(title="Manual") as doc:
    ...     contents = TableOfContents()
    ...     template = Markdown("# Setup\\n\\nRun it.\\n\\n## Linux")
    ...     results = Section("Results")
    >>> print(doc)
    # Manual
    <BLANKLINE>
    - [Setup](#setup)
      - [Linux](#linux)
    - [Results](#results)
    <BLANKLINE>
    ## Setup
    <BLANKLINE>
    Run it.
    <BLANKLINE>
    ### Linux
    <BLANKLINE>
    ## Results

    To add a file, read it: ``Markdown(Path("setup.md").read_text(encoding="utf-8"))``. Relative links and images aren't
    changed, so they have to work from the new document.

    Headings written in HTML, or inside a quote or a list, stay as they are and aren't in the table of contents. When
    the text starts with a line break, as triple-quoted strings usually do, its indentation is removed.
    """

    def __init__(self, text: str) -> None:
        if not isinstance(text, str):
            raise TypeError(
                f"Markdown needs a string, not {type(text).__name__}. To add a file, use "
                'path.read_text(encoding="utf-8").'
            )
        self.text = text

    def __repr__(self) -> str:
        return f"Markdown({textwrap.shorten(self.text, 60, placeholder='…')!r})"

    def render(self, ctx: RenderContext) -> str:
        text = re.sub(r"\r\n|\r", "\n", self.text.removeprefix("\ufeff"))
        if text.startswith("\n"):
            text = textwrap.dedent(text).strip("\n")
        lines = text.split("\n")
        found = find_headings(lines)
        if not found:
            return text
        shift = max(0, ctx.level + 1 - min(heading.level for heading in found))
        references = {_label(match[1]) for line in lines if (match := _DEFINITION.match(line))}
        output: list[str] = []
        position = 0
        for heading in found:
            level = min(heading.level + shift, MAX_LEVEL)
            output += lines[position : heading.start]
            output += _with_level(lines[heading.start : heading.end], heading, level)
            position = heading.end
            title = _without_references(heading.title, references)
            visible = visible_text(title).strip()
            if visible:
                anchor = slugify(visible, ctx.state(USED_ANCHORS))
                ctx.state(HEADINGS).append(Heading(self, level, title, anchor, toc=True))
        return "\n".join([*output, *lines[position:]])


def _with_level(lines: Sequence[str], heading: FoundHeading, level: int) -> Sequence[str]:
    """Return the lines of ``heading`` with another level, and everything else as it was."""
    if level == heading.level:
        return lines
    if not heading.underlined:
        return [lines[0].replace("#" * heading.level, "#" * level, 1)]
    if level == 2:
        return [*lines[:-1], lines[-1].replace("=", "-")]
    # Only levels 1 and 2 can be underlined. Without the line below, "#" at the end would not be part of the title.
    title = re.sub(r"(?:^|(?<=[ \t]))#+$", r"\\\g<0>", heading.title)
    return [f"{'#' * level} {title}"]


def _label(text: str) -> str:
    return " ".join(text.split()).casefold()


def _without_references(title: str, references: set[str]) -> str:
    """Replace the reference links of ``title``, such as ``[1.0.0]``, with their text."""

    def replace(match: re.Match[str]) -> str:
        return match[1] if _label(match[2] or match[1]) in references else match[0]

    return _REFERENCE.sub(replace, title) if references else title
