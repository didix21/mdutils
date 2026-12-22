# Python
#
# This module implements how to get the visible text of inline Markdown.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Get the visible text of inline Markdown, to build anchors and tables of contents from titles."""

import html
import re

__all__ = ["remove_links", "visible_text"]

_CODE = re.compile(r"(?<![\\`])(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)

# The label can contain one more level of brackets, such as an image inside a link. The destination can be in <...>,
# or have one level of parentheses, and a title can follow it.
_LABEL = r"\[((?:\\.|[^\[\]\\]|\[(?:\\.|[^\[\]\\])*\](?:\([^()]*\))?)*)\]"
_DESTINATION = r"\((?:<(?:\\.|[^<>\\])*>|\\.|[^()\\<]|\((?:\\.|[^()\\])*\))*\)"
_IMAGE = re.compile(rf"(?<!\\)!{_LABEL}{_DESTINATION}")
_LINK = re.compile(rf"(?<![\\!]){_LABEL}{_DESTINATION}")

_TAG = re.compile(r"(?<!\\)</?[A-Za-z][\w-]*(?:\s[^<>]*)?/?>")
_ENTITY = re.compile(r"(?<!\\)&#?\w+;")
_UNDERSCORES = re.compile(r"(?<![\\\w])(_+)(?=[^\s_])(.+?)(?<=[^\s_\\])\1(?!\w)")
_MARKERS = re.compile(r"(?<!\\)(?:\*+|~~)")
_ESCAPE = re.compile(r"\\([!-/:-@\[-`{-~])")


def remove_links(markdown: str) -> str:
    """Replace each link with its text, because Markdown can't have a link inside another.

    >>> remove_links("See **[the log](https://ci.example/1)** and `[x](y)`")
    'See **the log** and `[x](y)`'
    """
    text, codes = _take_code(markdown)
    text = _LINK.sub(r"\1", text)
    return re.sub("\x01(\\d+)\x01", lambda match: codes[int(match[1])][0], text)


def visible_text(markdown: str) -> str:
    """Return what a reader sees of ``markdown``, without images.

    >>> visible_text("**Build** `a_b` [log](https://ci.example/1) \\\\*")
    'Build a_b log *'
    """
    text, codes = _take_code(markdown)
    text = _LINK.sub(r"\1", _IMAGE.sub("", text))
    text = _TAG.sub("", text)
    text = _ENTITY.sub(lambda match: html.unescape(match[0]), text)
    text = _MARKERS.sub("", text)
    text = _UNDERSCORES.sub(r"\2", text)
    text = _ESCAPE.sub(r"\1", text)
    return re.sub("\x01(\\d+)\x01", lambda match: codes[int(match[1])][1], text)


def _take_code(markdown: str) -> tuple[str, list[tuple[str, str]]]:
    """Replace code spans, where nothing is Markdown, with marks. Return them too, as Markdown and as text."""
    codes: list[tuple[str, str]] = []

    def take(match: re.Match[str]) -> str:
        code = match[2]
        if code.startswith(" ") and code.endswith(" ") and code.strip():
            code = code[1:-1]
        codes.append((match[0], code))
        return f"\x01{len(codes) - 1}\x01"

    return _CODE.sub(take, markdown), codes
