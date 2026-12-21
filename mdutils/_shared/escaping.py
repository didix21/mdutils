# Python
#
# This module implements the escaping rules shared by the Markdown builders.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Escape text so that Markdown renders it literally.

The rules follow CommonMark and GitHub Flavored Markdown, and escape only what could change the output, so that
ordinary text such as ``snake_case``, ``C#``, ``1.9.2`` or URLs gets no extra backslashes.
"""

import re

__all__ = ["code_span", "escape_inline", "escape_table_cell", "link_destination", "link_title"]

# Characters that start or end inline syntax anywhere in a line: code spans, emphasis, strikethrough, links, raw HTML
# and autolinks, and table cells.
_ALWAYS = re.compile(r"[`*~\[\]<|]")

# A backslash is only special before ASCII punctuation (an escape) or at the end of a line (a hard line break).
_BACKSLASH = re.compile(r"\\(?=[!-/:-@\[-`{-~]|$)", re.MULTILINE)

# "_" can't open or close emphasis between two letters or digits, so snake_case_names stay as they are.
_UNDERSCORE = re.compile(r"(?<![^\W_])_|_(?![^\W_])")

# "&" only matters when it starts an entity or a numeric character reference, such as &copy; or &#169;.
_ENTITY = re.compile(r"&(?=#?\w+;)")

# Syntax that only counts at the start of a line, after up to three spaces: ATX headings, list items, blockquotes and
# setext underlines or thematic breaks.
_LINE_START = re.compile(
    r"^( {0,3})(?:(?P<mark>#{1,6}|-+|[+*]|>|=+)(?=[ \t]|$)|(?P<number>\d{1,9})(?P<delimiter>[.)])(?=[ \t]|$))",
    re.MULTILINE,
)


def escape_inline(text: str) -> str:
    """Escape ``text`` so that Markdown renders it literally, as inline content.

    >>> escape_inline("test_*_slow")
    'test\\\\_\\\\*\\\\_slow'
    >>> escape_inline("snake_case and C# 1.9.2")
    'snake_case and C# 1.9.2'
    >>> escape_inline("# not a heading")
    '\\\\# not a heading'
    """
    text = _BACKSLASH.sub(r"\\\\", text)
    text = _ALWAYS.sub(r"\\\g<0>", text)
    text = _UNDERSCORE.sub(r"\\_", text)
    text = _ENTITY.sub(r"\\&", text)
    return _LINE_START.sub(_escape_line_start, text)


def _escape_line_start(match: re.Match[str]) -> str:
    indent = match.group(1)
    if match.group("number") is not None:
        return f"{indent}{match.group('number')}\\{match.group('delimiter')}"
    mark = match.group("mark")
    # "*" is already escaped by _ALWAYS, which runs first, so it never reaches this point.
    return f"{indent}\\{mark}"


def escape_table_cell(value: object) -> str:
    """Keep Markdown cell content on one row and escape column separators.

    >>> escape_table_cell("a|b\\nc")
    'a\\\\|b<br>c'
    """
    return str(value).replace("|", r"\|").replace("\r\n", "<br>").replace("\r", "<br>").replace("\n", "<br>")


def code_span(text: str) -> str:
    """Return ``text`` as an inline code span, with enough backticks to contain any backticks in it.

    >>> code_span("x = 1")
    '`x = 1`'
    >>> code_span("a`b")
    '``a`b``'
    >>> code_span("`tick`")
    '`` `tick` ``'
    """
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * (longest + 1)
    # CommonMark strips one space from each side when both are present, so pad text that starts or ends with a
    # backtick, and text that already starts and ends with a space, to keep it exactly as given.
    if text.startswith("`") or text.endswith("`") or (text.startswith(" ") and text.endswith(" ") and text.strip()):
        text = f" {text} "
    return f"{fence}{text}{fence}"


def link_destination(url: str) -> str:
    """Return ``url`` in a form that can be used as a link or image destination.

    >>> link_destination("https://example.com/a_b")
    'https://example.com/a_b'
    >>> link_destination("my file.md")
    '<my file.md>'
    """
    if url and not re.search(r"[\s<>]", url) and _balanced_parentheses(url):
        return url
    return "<" + re.sub(r"[<>\\]", r"\\\g<0>", url) + ">"


def link_title(title: str) -> str:
    """Return ``title`` quoted for a link or image title.

    >>> link_title('Say "hi"')
    '"Say \\\\"hi\\\\""'
    """
    return '"' + re.sub(r'["\\]', r"\\\g<0>", title) + '"'


def _balanced_parentheses(text: str) -> bool:
    depth = 0
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0
