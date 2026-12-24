# Python
#
# This module implements the text blocks of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Blocks of text."""

import inspect
import re
import textwrap
from collections.abc import Callable
from typing import Protocol, TypeGuard, cast

from mdutils.elements.context import RenderContext
from mdutils.elements.core import Block
from mdutils.elements.inline import InlineContent, InlineElement, render_inline

__all__ = ["CodeBlock", "Divider", "Paragraph"]


class _InterpolationLike(Protocol):
    value: object
    conversion: str | None
    format_spec: str


class _TemplateLike(Protocol):
    strings: tuple[str, ...]
    interpolations: tuple[_InterpolationLike, ...]


def _is_template(value: object) -> TypeGuard[_TemplateLike]:
    return hasattr(value, "strings") and hasattr(value, "interpolations")


def _clean_code(text: str) -> str:
    code = re.sub(r"\r\n|\r", "\n", text)
    if code.startswith("\n"):
        return textwrap.dedent(code[1:]).rstrip()
    return code


def _format_interpolation(interpolation: _InterpolationLike, ctx: RenderContext | None) -> str:
    value = interpolation.value
    if interpolation.conversion is None and isinstance(value, InlineElement):
        return format(render_inline(value, ctx), interpolation.format_spec)

    if interpolation.conversion == "s":
        value = str(value)
    elif interpolation.conversion == "r":
        value = repr(value)
    elif interpolation.conversion == "a":
        value = ascii(value)
    elif interpolation.conversion is not None:
        raise ValueError(f"Unsupported conversion: {interpolation.conversion!r}")

    return format(value, interpolation.format_spec)


def _render_template(template: _TemplateLike, ctx: RenderContext | None, clean: Callable[[str], str]) -> str:
    marker = "\x00"
    while any(marker in literal for literal in template.strings):
        marker += "\x00"

    pieces: list[str] = []
    for index in range(len(template.interpolations)):
        pieces.append(template.strings[index])
        pieces.append(f"{marker}{index}{marker}")
    pieces.append(template.strings[-1])

    values = [_format_interpolation(interpolation, ctx) for interpolation in template.interpolations]
    pattern = re.compile(f"{re.escape(marker)}(\\d+){re.escape(marker)}")
    return pattern.sub(lambda match: values[int(match.group(1))], clean("".join(pieces)))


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
    separate part instead: ``Paragraph("Output: ", value)``. On Python 3.14 and later, a template string
    (``t"..."``) also works: mdutils removes the indentation from its literal parts before it inserts the values.
    """

    def __init__(self, *parts: InlineContent | _TemplateLike) -> None:
        for part in parts:
            if not isinstance(part, str | InlineElement) and not _is_template(part):
                raise TypeError(
                    f"Paragraph parts must be strings, inline elements, or template strings, not {type(part).__name__}"
                )
        self.parts = parts

    def __repr__(self) -> str:
        return f"Paragraph({', '.join(map(repr, self.parts))})"

    def render(self, ctx: RenderContext) -> str:
        if len(self.parts) == 1:
            only = self.parts[0]
            if isinstance(only, str):
                return inspect.cleandoc(only)
            if _is_template(only):
                return _render_template(only, ctx, inspect.cleandoc)

        out: list[str] = []
        for part in self.parts:
            if _is_template(part):
                out.append(_render_template(part, ctx, lambda text: text))
            else:
                out.append(render_inline(cast(InlineContent, part), ctx))
        return "".join(out)


class CodeBlock(Block):
    """A block of code, shown exactly as given. ``language`` turns on syntax highlighting.

    When the code starts with a line break, as triple-quoted strings usually do, its indentation and the line breaks
    around it are removed. Any other code isn't changed, so logs keep their indentation. A triple-quoted template
    string is cleaned the same way on Python 3.14 and later, before its values are inserted.

    >>> from mdutils.elements import Document
    >>> with Document() as doc:
    ...     block = CodeBlock('''
    ...         def add(a, b):
    ...             return a + b
    ...     ''', language="python")
    >>> print(doc)
    ```python
    def add(a, b):
        return a + b
    ```
    """

    def __init__(self, code: object, language: str = "") -> None:
        if re.search(r"[`\r\n]", language):
            raise ValueError("The language can't contain backticks or line breaks")
        self.code = code
        self.language = language

    def __repr__(self) -> str:
        return f"CodeBlock({self.code!r}, language={self.language!r})"

    def render(self, ctx: RenderContext) -> str:
        if _is_template(self.code):
            code = _render_template(self.code, None, _clean_code)
        else:
            code = _clean_code(str(self.code))
        longest = max((len(run) for run in re.findall(r"`+", code)), default=0)
        fence = "`" * max(3, longest + 1)
        return f"{fence}{self.language}\n{code.removesuffix(chr(10))}\n{fence}"


class Divider(Block):
    """A horizontal line between two parts of a document.

    It is written as ``***``, because ``---`` at the start of a file can be read as metadata.
    """

    def __repr__(self) -> str:
        return "Divider()"

    def render(self, ctx: RenderContext) -> str:
        return "***"
