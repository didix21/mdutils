# Python
#
# This module implements the inline elements of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Inline elements: text formatting, links and images that render inside a line of text.

Inline elements render as Markdown text, so they work inside f-strings and can be nested:

>>> from mdutils.elements import Bold, Code, Link, Text
>>> f"{Bold('Build')} {Code('a65cb8b')} passed, see {Link('the run', 'https://ci.example/1')}."
'**Build** `a65cb8b` passed, see [the run](https://ci.example/1).'

Plain strings are Markdown and are used as they are. Wrap text you don't control in :class:`Text` to escape it:

>>> f"{Bold(Text('test_*_slow'))}"
'**test\\\\_\\\\*\\\\_slow**'
"""

import html
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, ClassVar

from mdutils._shared.escaping import code_span, escape_inline, link_destination, link_title
from mdutils._shared.visible_text import visible_text

if TYPE_CHECKING:
    from mdutils.elements.context import RenderContext

__all__ = [
    "Bold",
    "Code",
    "Image",
    "InlineContent",
    "InlineElement",
    "Italic",
    "Link",
    "Strike",
    "Text",
    "render_inline",
]


class InlineElement(ABC):
    """Base class of every inline element.

    A subclass implements :meth:`__str__` to return its Markdown. Formatting with a format spec applies it to that
    Markdown, as for a string, and adding an inline element to a string gives a string.
    """

    @abstractmethod
    def __str__(self) -> str:
        """Return the element as Markdown."""

    def render(self, ctx: "RenderContext") -> str:
        """Return the element as Markdown, as part of a document.

        Override it when the element needs the rest of the document, or holds content that could need it. By default it
        is the same as ``str()``.
        """
        return str(self)

    def __format__(self, format_spec: str) -> str:
        return format(str(self), format_spec)

    def __add__(self, other: object) -> str:
        if isinstance(other, str | InlineElement):
            return str(self) + str(other)
        return NotImplemented

    def __radd__(self, other: object) -> str:
        if isinstance(other, str | InlineElement):
            return str(other) + str(self)
        return NotImplemented


InlineContent = str | InlineElement
"""Inline content: a Markdown string, used as it is, or an inline element."""


def render_inline(content: InlineContent, ctx: "RenderContext | None" = None) -> str:
    """Render ``content`` as part of the document of ``ctx``, or on its own without one.

    Elements that hold inline content call it, so that the content can use the render context.
    """
    if ctx is None or isinstance(content, str):
        return str(content)
    return content.render(ctx)


@dataclass(frozen=True)
class Text(InlineElement):
    """Text that renders literally: Markdown characters in it are escaped.

    Use it for data you don't control, such as test names, file names or user input. Only characters that would
    change the output are escaped, so ordinary text such as ``snake_case``, ``C#`` or ``1.9.2`` stays as it is.

    >>> str(Text("a|b *c*"))
    'a\\\\|b \\\\*c\\\\*'
    >>> str(Text(42))
    '42'
    """

    value: object

    def __str__(self) -> str:
        return escape_inline(str(self.value))


def _wrap(text: str, marker: str) -> str:
    """Wrap ``text`` in an emphasis ``marker``, keeping surrounding whitespace outside the markers.

    CommonMark ignores a marker that is next to whitespace on its inner side, so ``** x**`` is not bold. Empty
    content renders as nothing, because ``****`` alone on a line is a thematic break.
    """
    stripped = text.strip()
    if not stripped:
        return text
    start = text.index(stripped)
    return f"{text[:start]}{marker}{stripped}{marker}{text[start + len(stripped) :]}"


@dataclass(frozen=True)
class _Emphasis(InlineElement):
    """Base class of the elements that wrap their content in a marker."""

    _marker: ClassVar[str]

    content: InlineContent

    def __str__(self) -> str:
        return self._render(frozenset(), None)

    def render(self, ctx: "RenderContext") -> str:
        return self._render(frozenset(), ctx)

    def _render(self, active: frozenset[str], ctx: "RenderContext | None") -> str:
        """Render inside the ``active`` markers. A style that is already active adds nothing, and repeating its marker
        would change the meaning: ``**x**`` is bold, not italic twice."""
        if isinstance(self.content, _Emphasis):
            text = self.content._render(active | {self._marker}, ctx)
        else:
            text = render_inline(self.content, ctx)
        return text if self._marker in active else _wrap(text, self._marker)


@dataclass(frozen=True)
class Bold(_Emphasis):
    """Bold text.

    Markdown doesn't close bold, italic or strikethrough between punctuation and a letter, so ``Bold("Note:") + "text"``
    shows the asterisks. Put a space after the element, or keep the punctuation outside it.

    >>> str(Bold("important"))
    '**important**'
    >>> str(Bold(Italic("both")))
    '***both***'
    """

    _marker = "**"


@dataclass(frozen=True)
class Italic(_Emphasis):
    """Italic text.

    >>> str(Italic("emphasis"))
    '*emphasis*'
    """

    _marker = "*"


@dataclass(frozen=True)
class Strike(_Emphasis):
    """Strikethrough text (GitHub Flavored Markdown).

    >>> str(Strike("removed"))
    '~~removed~~'
    """

    _marker = "~~"


@dataclass(frozen=True)
class Code(InlineElement):
    """Inline code. The code is shown as given, with line breaks as spaces; backticks in it are handled.

    >>> str(Code("pip install mdutils"))
    '`pip install mdutils`'
    >>> str(Code("a`b"))
    '``a`b``'
    """

    code: object

    def __str__(self) -> str:
        return code_span(str(self.code))


@dataclass(frozen=True)
class Link(InlineElement):
    """A link: ``text`` is what the reader sees, ``url`` where it goes.

    >>> str(Link("mdutils", "https://github.com/didix21/mdutils"))
    '[mdutils](https://github.com/didix21/mdutils)'
    >>> str(Link(Bold("docs"), "https://mdutils.readthedocs.io", title="Read the docs"))
    '[**docs**](https://mdutils.readthedocs.io "Read the docs")'
    """

    text: InlineContent
    url: str
    title: str | None = None

    def __str__(self) -> str:
        return self._render(None)

    def render(self, ctx: "RenderContext") -> str:
        return self._render(ctx)

    def _render(self, ctx: "RenderContext | None") -> str:
        return f"[{render_inline(self.text, ctx)}]({_destination(self.url, self.title)})"


@dataclass(frozen=True)
class Image(InlineElement):
    """An image: ``alt`` describes it for readers who can't see it, ``src`` is its path or URL.

    To show an image on its own line, put it in a paragraph: ``Paragraph(Image(...))``.

    >>> str(Image("Build status", "https://ci.example/badge.svg"))
    '![Build status](https://ci.example/badge.svg)'

    ``width`` and ``height`` are in pixels, or a string such as ``"50%"``. Markdown has no size for images, so an image
    with one is written as HTML:

    >>> str(Image("Logo", "logo.png", width=200))
    '<img src="logo.png" alt="Logo" width="200">'

    To align an image, put its paragraph in :class:`~mdutils.elements.Aligned`.

    Put a caption in its own paragraph. Markdown isn't rendered in the line after an image with a size, if the image is
    alone in its line.
    """

    alt: InlineContent
    src: str
    title: str | None = None
    width: int | str | None = field(default=None, kw_only=True)
    height: int | str | None = field(default=None, kw_only=True)

    def __str__(self) -> str:
        return self._render(None)

    def render(self, ctx: "RenderContext") -> str:
        return self._render(ctx)

    def _render(self, ctx: "RenderContext | None") -> str:
        alt = render_inline(self.alt, ctx)
        if self.width is None and self.height is None:
            return f"![{alt}]({_destination(self.src, self.title)})"
        attributes = {
            "src": self.src.replace("\r", "%0D").replace("\n", "%0A"),
            "alt": visible_text(alt),
            "title": self.title,
            "width": self.width,
            "height": self.height,
        }
        return f"<img {' '.join(_attribute(*item) for item in attributes.items() if item[1] is not None)}>"


def _destination(url: str, title: str | None) -> str:
    if title is None:
        return link_destination(url)
    return f"{link_destination(url)} {link_title(title)}"


def _attribute(name: str, value: object) -> str:
    """Return an HTML attribute. Line breaks become spaces, because a blank line would end the HTML."""
    text = re.sub(r"[\r\n]+\s*", " ", str(value))
    return f'{name}="{html.escape(text)}"'
