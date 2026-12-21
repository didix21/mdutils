import html
import random
import re

import pytest

from mdutils._shared.escaping import code_span, escape_inline, escape_table_cell, link_destination, link_title

# Text that contains Markdown syntax and must render literally once escaped.
SYNTAX = [
    "test_*_slow",
    "a|b",
    "_x_",
    "a*b*c",
    "**bold**",
    "~~x~~",
    "`code`",
    "[x](y)",
    "![alt](src)",
    "<div>",
    "a < b",
    "&copy; and &#169;",
    "end\\",
    "a\\*b",
    "__init__",
    "# heading",
    "###### heading",
    "- item",
    "+ item",
    "* item",
    "> quote",
    ">quote",
    ">",
    "Hi!",
    "1. one",
    "1) one",
    "2024. was a year",
    "---",
    "- - -",
    "***",
    "___",
    "===",
    "text\n---",
    "text\n===",
    "a\n# b\n1. c\n> d",
]

# Ordinary text that needs no escaping and must come out unchanged.
ORDINARY = [
    "",
    "plain text",
    "snake_case_name",
    "C#",
    "1.9.2",
    "v1.9.2-rc1",
    "#1 priority",
    "+1 vote",
    "-5 degrees",
    "--flag",
    "1.5x faster",
    "AT&T",
    "a -> b",
    "C:\\Users\\name",
    "https://example.com/my_page?q=1&r=2",
    "user@example.com",
    "100%",
    "it's (fine)",
    "naïve café",
]


@pytest.mark.parametrize("text", SYNTAX)
def test_escaped_syntax_renders_literally(text, to_text):
    assert to_text(escape_inline(text)) == text


@pytest.mark.parametrize("text", SYNTAX)
def test_escaped_syntax_renders_as_a_single_paragraph(text, to_html):
    rendered = to_html(escape_inline(text))
    assert rendered.startswith("<p>")
    assert rendered.count("<p>") == 1
    for tag in ("<em>", "<strong>", "<s>", "<code>", "<a ", "<img", "<h", "<li>", "<blockquote>", "<hr"):
        assert tag not in rendered


@pytest.mark.parametrize("text", ORDINARY)
def test_ordinary_text_is_unchanged(text):
    assert escape_inline(text) == text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("test_*_slow", r"test\_\*\_slow"),
        ("a|b", r"a\|b"),
        ("# not a heading", r"\# not a heading"),
        ("  - indented item", r"  \- indented item"),
        ("  >quote", r"  \>quote"),
        ("  12) x", r"  12\) x"),
        ("Hi!", r"Hi\!"),
        ("Hi! there", "Hi! there"),
        ("2024. was", r"2024\. was"),
        ("&copy;", r"\&copy;"),
        ("end\\", "end\\\\"),
        ("x \\ y", "x \\ y"),
    ],
)
def test_escape_inline_output(text, expected):
    assert escape_inline(text) == expected


def test_line_start_rules_apply_to_every_line():
    assert escape_inline("a\n- b\n# c") == "a\n\\- b\n\\# c"


@pytest.mark.parametrize("newline", ["\n", "\r\n", "\r"])
def test_every_line_ending_is_recognised(newline, to_html):
    text = newline.join(["a\\", "# b", "1. c", ">d", "-", "e"])
    assert html.unescape(to_html(escape_inline(text))) == "<p>a\\\n# b\n1. c\n>d\n-\ne</p>"


def test_random_text_renders_literally(to_html):
    generator = random.Random(161)
    for _ in range(5000):
        text = "".join(generator.choices("ab1 _*~`[]()<>|\\&#;!-+=.:\n", k=generator.randint(1, 8))).strip()
        # Markdown drops spaces around line breaks, and a blank line starts a new paragraph.
        text = re.sub(r"\s*\n\s*", "\n", text)
        if text:
            assert html.unescape(to_html(escape_inline(text))) == f"<p>{text}</p>", repr(text)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("x = 1", "`x = 1`"),
        ("a`b", "``a`b``"),
        ("a``b`c", "```a``b`c```"),
        ("`tick`", "`` `tick` ``"),
        ("  padded  ", "`   padded   `"),
        (" ", "` `"),
        ("*not emphasis*", "`*not emphasis*`"),
        ("", ""),
        ("a\nb", "`a b`"),
        ("a\r\n\r\nb", "`a  b`"),
    ],
)
def test_code_span_output(code, expected):
    assert code_span(code) == expected


@pytest.mark.parametrize("code", ["x = 1", "a`b", "a``b`c", "`tick`", "  padded  ", "*_[x]_*", "<b>&amp;</b>"])
def test_code_span_shows_code_exactly(code, to_html):
    rendered = to_html(code_span(code))
    assert rendered.startswith("<p><code>") and rendered.endswith("</code></p>")
    assert html.unescape(rendered[len("<p><code>") : -len("</code></p>")]) == code


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://example.com/a_b?q=1&r=2", "https://example.com/a_b?q=1&r=2"),
        ("https://en.wikipedia.org/wiki/Python_(language)", "https://en.wikipedia.org/wiki/Python_(language)"),
        ("docs/my file.md", "<docs/my file.md>"),
        ("a)b", "<a)b>"),
        ("a<b>", "<a\\<b\\>>"),
        ("", "<>"),
        ("a\nb", "a%0Ab"),
    ],
)
def test_link_destination(url, expected):
    assert link_destination(url) == expected


@pytest.mark.parametrize(
    "url", ["docs/my file.md", "a)b", "a(b", "https://example.com/x_(y)", "/?a=1&copy;=2", "a b&copy;"]
)
def test_link_destination_keeps_the_url(url, to_html):
    rendered = to_html(f"[x]({link_destination(url)})")
    assert rendered.startswith('<p><a href="')
    href = html.unescape(rendered[len('<p><a href="') : rendered.index('">')])
    assert href.replace("%20", " ") == url


@pytest.mark.parametrize("url", [r"a\_b", r"C:\_tmp\!a", r"a b\_c", "end\\", r"\<x>"])
def test_link_destination_keeps_backslashes(url, to_html):
    href = to_html(f"[x]({link_destination(url)})").split('"')[1]
    assert href.replace("%5C", "\\").replace("%20", " ").replace("%3C", "<").replace("%3E", ">") == url


@pytest.mark.parametrize("title", ["&copy;", r"a\_b", "end\\", 'Say "hi"', r"\"x"])
def test_link_title_keeps_the_title(title, to_html):
    rendered = to_html(f"[x](u {link_title(title)})")
    assert html.unescape(rendered) == f'<p><a href="u" title="{title}">x</a></p>'


def test_link_title_is_a_single_line():
    assert link_title("a\n\n# b") == '"a # b"'


@pytest.mark.parametrize(
    ("title", "expected"), [("Hello", '"Hello"'), ('Say "hi"', '"Say \\"hi\\""'), ("a\\b", '"a\\b"')]
)
def test_link_title(title, expected):
    assert link_title(title) == expected


def test_escape_table_cell_is_importable_from_the_table_module():
    from mdutils.tools.Table import escape_table_cell as from_table

    assert from_table is escape_table_cell
