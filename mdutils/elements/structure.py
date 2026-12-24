# Python
#
# This module implements the blocks that give structure to a document.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Blocks that give structure to a document."""

import html
import re
import warnings
from dataclasses import InitVar, dataclass, field, replace
from typing import Literal, get_args

from mdutils._shared.anchors import slugify
from mdutils._shared.escaping import link_destination
from mdutils._shared.visible_text import remove_links, visible_text
from mdutils.elements._alignment import Alignment, read_alignment
from mdutils.elements.context import FLAVOR, RenderContext, StateKey
from mdutils.elements.core import Block, Container, detached
from mdutils.elements.inline import InlineContent, render_inline
from mdutils.elements.text import Paragraph
from mdutils.errors import NestingError

__all__ = ["HEADINGS", "Alert", "AlertKind", "Aligned", "Details", "Heading", "Quote", "Section", "TableOfContents"]

MAX_LEVEL = 6

AlertKind = Literal["note", "tip", "important", "warning", "caution"]
"""The kinds of alert that GitHub has."""


@dataclass(frozen=True)
class Heading:
    """A heading of the document, in ``ctx.state(HEADINGS)``.

    Attributes:
        element: The section, document or existing Markdown that the heading belongs to.
        level: The heading level, from 1 to 6.
        title: The title, as Markdown.
        anchor: The name to link to it, without ``#``, as GitHub generates it. It leaves out deferred text.
        toc: Whether tables of contents include it.
    """

    element: Block
    level: int
    title: str
    anchor: str
    toc: bool


HEADINGS: StateKey[list[Heading]] = StateKey("headings", list)
"""The headings rendered so far, in order. Read them in a :meth:`RenderContext.defer` function to have all of them."""

USED_ANCHORS: StateKey[dict[str, int]] = StateKey("used anchors", dict)


@dataclass(eq=False)
class Section(Container):
    """A heading and the content under it. The heading level comes from how deep the section is nested.

    With ``toc=False``, tables of contents leave out the section and the sections inside it.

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
    toc: bool = field(default=True, kw_only=True)

    def render(self, ctx: RenderContext) -> str:
        inner = ctx.nested()
        if inner.level > MAX_LEVEL:
            raise NestingError(f"Sections can't be nested this deep: Markdown has only {MAX_LEVEL} heading levels.")
        headings = ctx.state(HEADINGS)
        first = len(headings)
        # The heading goes first, so that repeated titles get their anchors in document order.
        title = heading(self, self.title, inner)
        content = inner.render(self.children)
        if not self.toc:
            headings[first:] = [replace(item, toc=False) for item in headings[first:]]
        return f"{title}\n\n{content}" if content else title


def heading(element: Block, title: InlineContent, ctx: RenderContext, *, toc: bool = True) -> str:
    """Return ``title`` as a heading of level ``ctx.level``, and add it to the headings of the document."""
    # A heading is a single line, and Markdown removes "#" characters at the end of it.
    text = render_inline(title, ctx).strip()
    lines = re.split(r"\s*[\r\n]\s*", text)
    if len(lines) > 1:
        warnings.warn(
            f"The title {lines[0]!r} has several lines, and a heading is a single line, so they were joined. Put the "
            "other lines in a Paragraph or a CodeBlock.",
            UserWarning,
            stacklevel=2,
        )
        text = " ".join(lines)
    text = re.sub(r"(?:^|(?<=[ \t]))#+$", r"\\\g<0>", text)
    anchor = slugify(visible_text(re.sub("\x00[^\x00]*\x00", "", text)), ctx.state(USED_ANCHORS))
    ctx.state(HEADINGS).append(Heading(element, ctx.level, text, anchor, toc))
    return f"{'#' * ctx.level} {text}".rstrip()


class TableOfContents(Block):
    """A list of links to the sections of the document, wherever it is placed.

    ``depth`` is how many heading levels to include, starting from the highest one. The document title isn't included.

    >>> from mdutils.elements import Document
    >>> with Document(title="Report") as doc:
    ...     contents = TableOfContents(depth=2)
    ...     with Section("Summary"):
    ...         inner = Section("Totals")
    >>> print(doc)
    # Report
    <BLANKLINE>
    - [Summary](#summary)
      - [Totals](#totals)
    <BLANKLINE>
    ## Summary
    <BLANKLINE>
    ### Totals
    """

    def __init__(self, depth: int = MAX_LEVEL) -> None:
        if depth < 1:
            raise ValueError("The depth of a table of contents must be 1 or more")
        self.depth = depth

    def __repr__(self) -> str:
        return f"TableOfContents(depth={self.depth})"

    def render(self, ctx: RenderContext) -> str:
        return ctx.defer(lambda: self._list([item for item in ctx.state(HEADINGS) if item.toc]))

    def _list(self, headings: list[Heading]) -> str:
        top = min((item.level for item in headings), default=0)
        lines = []
        parents: list[int] = []
        for item in headings:
            if item.level - top >= self.depth:
                continue
            while parents and parents[-1] >= item.level:
                parents.pop()
            link = f"[{remove_links(item.title)}]({link_destination('#' + item.anchor)})"
            lines.append(f"{'  ' * len(parents)}- {link}")
            parents.append(item.level)
        return "\n".join(lines)


class Quote(Container):
    """A quote.

    ``text`` is its first paragraph. For other blocks, use the quote in a ``with``.

    >>> from mdutils.elements import BulletList, Document
    >>> with Document() as doc:
    ...     quote = Quote("Simple is better than complex.")
    ...     with Quote("From the Zen of Python:"):
    ...         lines = BulletList(["Flat is better than nested.", "Readability counts."])
    >>> print(doc)
    > Simple is better than complex.
    <BLANKLINE>
    > From the Zen of Python:
    >
    > - Flat is better than nested.
    > - Readability counts.
    """

    def __init__(self, text: InlineContent | None = None) -> None:
        _add_text(self, text)

    def __repr__(self) -> str:
        return "Quote()"

    def render(self, ctx: RenderContext) -> str:
        return _quote(ctx.render(self.children))


@dataclass(eq=False)
class Alert(Container):
    """A box that stands out, such as a note or a warning.

    GitHub shows it with a color and an icon, only when it isn't inside another element. When the document has another
    flavor, it is a quote that starts with the kind in bold.

    ``text`` is its first paragraph. For other blocks, use the alert in a ``with``.

    >>> from mdutils.elements import Document
    >>> with Document() as doc:
    ...     alert = Alert("warning", "3 tests failed.")
    >>> print(doc)
    > [!WARNING]
    > 3 tests failed.
    """

    kind: AlertKind
    text: InitVar[InlineContent | None] = None

    def __post_init__(self, text: InlineContent | None) -> None:
        if self.kind not in get_args(AlertKind):
            raise ValueError(f"The kind of an alert must be one of {', '.join(get_args(AlertKind))}, not {self.kind!r}")
        _add_text(self, text)

    def render(self, ctx: RenderContext) -> str:
        content = ctx.render(self.children)
        if not content:
            return ""
        if ctx.state(FLAVOR) == "github":
            return _quote(f"[!{self.kind.upper()}]\n{content}")
        return _quote(f"**{self.kind.capitalize()}**\n\n{content}")


def _add_text(container: Container, text: InlineContent | None) -> None:
    """Add ``text`` to ``container`` as a paragraph."""
    if text is not None:
        with detached():
            paragraph = Paragraph(text)
        container.add(paragraph)


def _quote(text: str) -> str:
    return "\n".join(f"> {line}" if line else ">" for line in text.split("\n")) if text else ""


@dataclass(eq=False)
class Details(Container):
    """Content that is hidden until the reader opens it.

    ``summary`` is always visible. It is plain text, not Markdown, because it goes inside HTML. With ``open=True`` the
    content is visible at first.

    >>> from mdutils.elements import CodeBlock, Document
    >>> with Document() as doc:
    ...     with Details("Log"):
    ...         log = CodeBlock("ok")
    >>> print(doc)
    <details>
    <summary>Log</summary>
    <BLANKLINE>
    ```
    ok
    ```
    <BLANKLINE>
    </details>
    """

    summary: str
    open: bool = field(default=False, kw_only=True)

    def render(self, ctx: RenderContext) -> str:
        summary = html.escape(" ".join(self.summary.split()), quote=False)
        parts = [f"<details{' open' if self.open else ''}>\n<summary>{summary}</summary>", ctx.render(self.children)]
        return "\n\n".join([*filter(None, parts), "</details>"])


class Aligned(Container):
    """Content aligned to the ``"left"``, ``"center"`` or ``"right"``, such as an image.

    Markdown has no alignment, so the content goes inside HTML. The members of :class:`Align` work too.

    >>> from mdutils.elements import Document, Image, Paragraph
    >>> with Document() as doc:
    ...     with Aligned("center"):
    ...         logo = Paragraph(Image("Logo", "logo.png", width=200))
    >>> print(doc)
    <div align="center">
    <BLANKLINE>
    <img src="logo.png" alt="Logo" width="200">
    <BLANKLINE>
    </div>
    """

    def __init__(self, align: Alignment) -> None:
        self.align = read_alignment(align)

    def __repr__(self) -> str:
        return f"Aligned({self.align!r})"

    def render(self, ctx: RenderContext) -> str:
        content = ctx.render(self.children)
        return f'<div align="{self.align}">\n\n{content}\n\n</div>' if content else ""
