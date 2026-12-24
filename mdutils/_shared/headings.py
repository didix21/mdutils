# Python
#
# This module finds the headings of a Markdown text.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Find the headings of existing Markdown, and where they are, without parsing the rest.

Only what can hide a heading is recognized: code, HTML, quotes, lists and metadata at the start of a file.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass

__all__ = ["FoundHeading", "find_headings"]

_ATX = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*))?$")
_ATX_END = re.compile(r"(?:^|[ \t]+)#+[ \t]*$")
_SETEXT = re.compile(r" {0,3}(=+|-+)[ \t]*$")
_FENCE = re.compile(r" {0,3}(`{3,}(?=[^`]*$)|~{3,})")
_DIVIDER = re.compile(r" {0,3}([-*_])[ \t]*(?:\1[ \t]*){2,}$")
_QUOTE = re.compile(r" {0,3}>")
_ITEM = re.compile(r"( {0,3})([-*+]|(\d{1,9})[.)])([ \t]+(?=\S)|[ \t]*$)")
_DEFINITION = re.compile(r" {0,3}\[(?:\\.|[^\[\]\\])+\]:[ \t]*\S")
_METADATA = re.compile(r"[\w-]+[ \t]*:")

# HTML blocks, as in https://spec.commonmark.org/0.31.2/#html-blocks: how they start, and the text that ends them.
_HTML_UNTIL = (
    (
        re.compile(r" {0,3}<(?:pre|script|style|textarea)(?:[\s>]|$)", re.I),
        re.compile(r"</(?:pre|script|style|textarea)>", re.I),
    ),
    (re.compile(r" {0,3}<!--"), re.compile(r"-->")),
    (re.compile(r" {0,3}<\?"), re.compile(r"\?>")),
    (re.compile(r" {0,3}<![A-Za-z]"), re.compile(r">")),
    (re.compile(r" {0,3}<!\[CDATA\["), re.compile(r"\]\]>")),
)
# These end at a blank line.
_HTML_BLOCK = re.compile(
    r" {0,3}</?(?:address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|details|dialog|"
    r"dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|head|header|hr|html|iframe|legend|li|"
    r"link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|search|section|summary|table|tbody|td|tfoot|th|"
    r"thead|title|tr|track|ul)(?:\s|/?>|$)",
    re.I,
)
_HTML_TAG = re.compile(
    r" {0,3}<(?:/[A-Za-z][A-Za-z0-9-]*\s*|"
    r"[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z_:][\w.:-]*(?:\s*=\s*(?:[^\s\"'=<>`]+|'[^']*'|\"[^\"]*\"))?)*\s*/?)>\s*$"
)


@dataclass(frozen=True)
class FoundHeading:
    """A heading of a text.

    Attributes:
        level: From 1 to 6.
        title: The title, as Markdown, in one line.
        start: Index of its first line.
        end: Index of the line after it.
        underlined: Whether it has a line of ``=`` or ``-`` below, instead of ``#`` before.
    """

    level: int
    title: str
    start: int
    end: int
    underlined: bool


def find_headings(lines: Sequence[str]) -> list[FoundHeading]:
    """Return the headings of a Markdown text, given its lines without line breaks.

    Headings inside quotes and lists aren't included, because they don't divide the document.

    >>> for heading in find_headings(["# Setup", "```", "# a comment", "```", "Linux", "---"]):
    ...     print(heading.level, heading.title, heading.start, heading.end)
    1 Setup 0 1
    2 Linux 4 6
    """
    found: list[FoundHeading] = []
    paragraph: int | None = None  # First line of the open paragraph.
    lazy = False  # Whether the line before can continue in this one, from inside a quote or a list.
    index = _skip_metadata(lines)
    while index < len(lines):
        line = lines[index]
        if not line.strip(" \t"):
            paragraph, lazy = None, False
            index += 1
        elif _indentation(line) >= 4:
            index += 1  # Code, or another line of the paragraph.
        elif match := _FENCE.match(line):
            paragraph, lazy = None, False
            index = _skip_fence(lines, index + 1, match[1])
        elif match := _ATX.match(line):
            title = _ATX_END.sub("", match[2] or "").strip(" \t")
            found.append(FoundHeading(len(match[1]), title, index, index + 1, underlined=False))
            paragraph, lazy = None, False
            index += 1
        elif paragraph is not None and (match := _SETEXT.match(line)):
            title = " ".join(part.strip(" \t") for part in lines[paragraph:index])
            found.append(FoundHeading(1 if match[1][0] == "=" else 2, title, paragraph, index + 1, underlined=True))
            paragraph = None
            index += 1
        elif _DIVIDER.match(line):
            paragraph, lazy = None, False
            index += 1
        elif _QUOTE.match(line):
            paragraph, lazy = None, True
            index += 1
        elif (match := _ITEM.match(line)) and not (paragraph is not None and _is_text(match)):
            paragraph = None
            index, lazy = _skip_item(lines, index, match)
        elif (end := _skip_html(lines, index, in_paragraph=paragraph is not None or lazy)) > index:
            paragraph, lazy = None, False
            index = end
        else:
            if paragraph is None and not lazy and not _DEFINITION.match(line):
                paragraph = index
            index += 1
    return found


def _indentation(line: str) -> int:
    expanded = line.expandtabs(4)
    return len(expanded) - len(expanded.lstrip(" "))


def _skip_metadata(lines: Sequence[str]) -> int:
    """Return the line after the metadata (front matter) at the start of a file, or 0."""
    if len(lines) > 2 and lines[0].rstrip() == "---" and _METADATA.match(lines[1]):
        for index in range(2, len(lines)):
            if lines[index].rstrip() == "---":
                return index + 1
    return 0


def _skip_fence(lines: Sequence[str], index: int, fence: str) -> int:
    end = re.compile(rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*$")
    while index < len(lines) and not end.match(lines[index]):
        index += 1
    return index + 1


def _is_text(item: re.Match[str]) -> bool:
    """Whether what looks like a list item is text when it comes right after a paragraph."""
    return item.end() == len(item.string) or item[3] not in (None, "1")


def _skip_item(lines: Sequence[str], index: int, item: re.Match[str]) -> tuple[int, bool]:
    """Return the line after a list item, and whether its text can continue there."""
    marker = len(item[1]) + len(item[2])
    empty = item.end() == len(item.string)
    # Five or more spaces after the marker are one space and indented code.
    spaces = len(item.string[: item.end()].expandtabs(4)) - marker
    content = marker + (spaces if not empty and spaces < 5 else 1)
    index += 1
    if empty and index < len(lines) and not lines[index].strip(" \t"):
        return index, False  # An item can start with only one blank line.
    blank = empty
    while index < len(lines):
        line = lines[index]
        if line.strip(" \t"):
            if _indentation(line) < content:
                break
            blank = False
        else:
            blank = True
        index += 1
    return index, not blank


def _skip_html(lines: Sequence[str], index: int, *, in_paragraph: bool) -> int:
    """Return the line after the HTML block that starts at ``index``, or ``index`` if there is none."""
    line = lines[index]
    for start, end in _HTML_UNTIL:
        if match := start.match(line):
            position = match.end()
            while index < len(lines) and not end.search(lines[index], position if lines[index] is line else 0):
                index += 1
                position = 0
            return index + 1
    if _HTML_BLOCK.match(line) or (not in_paragraph and _HTML_TAG.match(line)):
        while index < len(lines) and lines[index].strip(" \t"):
            index += 1
    return index
