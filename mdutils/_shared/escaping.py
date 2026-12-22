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

__all__ = ["code_span", "escape_inline", "escape_table_cell", "link_destination", "link_title", "table_cell"]

# Characters that start or end inline syntax anywhere in a line: code spans, emphasis, strikethrough, links, raw HTML
# and autolinks, and table cells.
_ALWAYS = re.compile(r"[`*~\[\]<|]")

# A backslash is only special before ASCII punctuation (an escape) or at the end of a line (a hard line break).
_BACKSLASH = re.compile(r"\\(?=[!-/:-@\[-`{-~\r\n]|\Z)")

# "_" can't open or close emphasis between two letters or digits, so snake_case_names stay as they are.
_UNDERSCORE = re.compile(r"(?<![^\W_])_|_(?![^\W_])")

# "&" only matters when it starts an entity or a numeric character reference, such as &copy; or &#169;.
_ENTITY = re.compile(r"&(?=#?\w+;)")

# "!" at the end of the text would turn a link that follows it into an image.
_FINAL_BANG = re.compile(r"!\Z")

# Syntax that only counts at the start of a line, after up to three spaces: blockquotes, which need no space after the
# marker, and ATX headings, list items and setext underlines or thematic breaks, which do. "*" is in _ALWAYS.
_LINE_START = re.compile(
    r"(?:^|(?<=\r))(?P<before> {0,3}(?:\d{1,9}(?=[.)](?:[ \t\r\n]|\Z)))?)"
    r"(?P<mark>>|(?:#{1,6}|-+|\+|=+|(?<=\d)[.)])(?=[ \t\r\n]|\Z))",
    re.MULTILINE,
)

# Applied in order. Backslashes go first, so that the ones added by the other rules aren't escaped again.
_INLINE_RULES = (
    (_BACKSLASH, r"\\\\"),
    (_ALWAYS, r"\\\g<0>"),
    (_UNDERSCORE, r"\\_"),
    (_ENTITY, r"\\&"),
    (_FINAL_BANG, r"\\!"),
    (_LINE_START, r"\g<before>\\\g<mark>"),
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
    for pattern, replacement in _INLINE_RULES:
        text = pattern.sub(replacement, text)
    return text


def escape_table_cell(value: object) -> str:
    """Keep Markdown cell content on one row and escape column separators.

    >>> escape_table_cell("a|b\\nc")
    'a\\\\|b<br>c'
    """
    return str(value).replace("|", r"\|").replace("\r\n", "<br>").replace("\r", "<br>").replace("\n", "<br>")


def table_cell(markdown: str) -> str:
    """Return inline Markdown as a table cell: on one line, and with the column separators in it escaped.

    Unlike :func:`escape_table_cell`, it leaves separators that are already escaped as they are.

    >>> table_cell(r"`a|b` and a\\|b")
    '`a\\\\|b` and a\\\\|b'
    """
    text = re.sub(r"(?<!\\)((?:\\\\)*)\|", r"\1\\|", markdown.strip())
    return re.sub(r"\r\n|\r|\n", "<br>", text)


def code_span(text: str) -> str:
    """Return ``text`` as an inline code span, with enough backticks to contain any backticks in it.

    >>> code_span("x = 1")
    '`x = 1`'
    >>> code_span("a`b")
    '``a`b``'
    >>> code_span("`tick`")
    '`` `tick` ``'

    Markdown shows a line break in a code span as a space, so line breaks are written as spaces. Otherwise a blank line
    would end the code span. Empty code gives an empty string, because Markdown has no empty code span.
    """
    if not text:
        return ""
    text = re.sub(r"\r\n|\r|\n", " ", text)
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

    Backslashes and entities are escaped where Markdown would change them, and line breaks are percent-encoded because
    a destination can't contain them.
    """
    url = _BACKSLASH.sub(r"\\\\", url)
    url = _ENTITY.sub(r"\\&", url)
    url = url.replace("\r", "%0D").replace("\n", "%0A")
    if url and not re.search(r"[\s<>]", url) and _balanced_parentheses(url):
        return url
    return "<" + re.sub(r"[<>]", r"\\\g<0>", url) + ">"


def link_title(title: str) -> str:
    """Return ``title`` quoted for a link or image title.

    >>> link_title('Say "hi"')
    '"Say \\\\"hi\\\\""'

    Line breaks become spaces, because a blank line would end the link.
    """
    title = re.sub(r"[\r\n]+\s*", " ", title)
    title = _BACKSLASH.sub(r"\\\\", title)
    title = _ENTITY.sub(r"\\&", title)
    return '"' + title.replace('"', r"\"") + '"'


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
