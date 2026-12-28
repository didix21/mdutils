import pytest

from mdutils._shared.visible_text import remove_links, visible_text


@pytest.mark.parametrize(
    "markdown",
    [
        "plain",
        "**bold** and *italic* and ~~strike~~",
        "***both***",
        "_under_ __double__ snake_case",
        r"\_x\_ \*y\* \[z\]",
        "`a_b` and `` `x` ``",
        "`[x](y) **z** <b>`",
        "[text](https://example.com/a_(b))",
        '[text](a(b(c(d))) "title") and [more](u)',
        r"[text](a(b(c\)d)))",
        '[**bold** text](<my file.md> "title")',
        "[text](<my file (v2.md>)",
        "[`code`](u) end",
        "press <kbd>Ctrl</kbd>",
        r"a \<b\> c",
        "&copy; &amp; AT&T",
        r"\&copy;",
        "1 < 2",
    ],
)
def test_visible_text_is_what_a_reader_sees(markdown, to_text):
    assert visible_text(markdown) == to_text(markdown)


@pytest.mark.parametrize(
    ("markdown", "expected"),
    [
        ("![logo](a.png) Name", " Name"),
        ("![logo](a(b(c)).png) Name", " Name"),
        ("[![b](x.svg)](u) Name", " Name"),
        ("[a [b] c](u)", "a [b] c"),
    ],
)
def test_visible_text_of_images_and_brackets(markdown, expected):
    assert visible_text(markdown) == expected


@pytest.mark.parametrize(
    ("markdown", "expected"),
    [
        ("**[a](u)** b", "**a** b"),
        ("`[a](u)`", "`[a](u)`"),
        ("![a](u)", "![a](u)"),
        ("[one](a(b(c))) and [two](d(e(f)))", "one and two"),
        ("[unclosed](a(b(c))", "[unclosed](a(b(c))"),
        ("`[x](a(b(c)))`", "`[x](a(b(c)))`"),
        ("[![a](b)](c)", "![a](b)"),
        ("[![a](b(c(d)))](e(f(g)))", "![a](b(c(d)))"),
        ("[invalid](<url) and [valid](url)", "[invalid](<url) and valid"),
        (r"\[a](u)", r"\[a](u)"),
    ],
)
def test_remove_links(markdown, expected):
    assert remove_links(markdown) == expected
