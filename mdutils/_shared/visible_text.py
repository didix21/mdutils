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

# The label can contain one more level of brackets, such as an image inside a link.
_LABEL = r"\[((?:\\.|[^\[\]\\]|\[(?:\\.|[^\[\]\\])*\](?:\([^()]*\))?)*)\]"
_IMAGE = re.compile(rf"(?<!\\)!{_LABEL}\(")
_LINK = re.compile(rf"(?<![\\!]){_LABEL}\(")
_DESTINATION_TOKEN = re.compile(r"\\.|<(?:\\.|[^<>\\])*>|[()\\<]")

_TAG = re.compile(r"(?<!\\)</?[A-Za-z][\w-]*(?:\s[^<>]*)?/?>")
_ENTITY = re.compile(r"(?<!\\)&#?\w+;")
_UNDERSCORES = re.compile(r"(?<![\\\w])(_+)(?=[^\s_])(.+?)(?<=[^\s_\\])\1(?!\w)")
_MARKERS = re.compile(r"(?<!\\)(?:\*+|~~)")
_ESCAPE = re.compile(r"\\([!-/:-@\[-`{-~])")


def _replace_links(text: str, *, images: bool = False) -> str:
    """Keep link labels or drop images, skipping the entire balanced destination."""
    if "](" not in text or (images and "![" not in text):
        return text

    # Pair parentheses once, even for malformed input. Escapes and <...> destinations are opaque.
    stack: list[int] = []
    ends: dict[int, int] = {}
    for token in _DESTINATION_TOKEN.finditer(text):
        if token[0] == "(":
            stack.append(token.start())
        elif token[0] == ")" and stack:
            ends[stack.pop()] = token.end()
        elif token[0] in ("<", "\\"):
            stack.clear()  # An incomplete angle destination or escape invalidates the link.

    parts: list[str] = []
    start = 0
    for match in (_IMAGE if images else _LINK).finditer(text):
        end = ends.get(match.end() - 1)
        if match.start() < start or end is None:
            continue
        parts.append(text[start : match.start()])
        if not images:
            parts.append(match[1])
        start = end
    parts.append(text[start:])
    return "".join(parts)


def remove_links(markdown: str) -> str:
    """Replace each link with its text, because Markdown can't have a link inside another.

    >>> remove_links("See **[the log](https://ci.example/1)** and `[x](y)`")
    'See **the log** and `[x](y)`'
    """
    text, codes = _take_code(markdown)
    text = _replace_links(text)
    return re.sub("\x01(\\d+)\x01", lambda match: codes[int(match[1])][0], text)


def visible_text(markdown: str) -> str:
    """Return what a reader sees of ``markdown``, without images.

    >>> visible_text("**Build** `a_b` [log](https://ci.example/1) \\\\*")
    'Build a_b log *'
    """
    text, codes = _take_code(markdown)
    text = _replace_links(_replace_links(text, images=True))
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
