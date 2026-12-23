import dataclasses

import pytest

from mdutils.elements import Bold, Code, Image, InlineElement, Italic, Link, Strike, Text


@pytest.mark.parametrize(
    ("element", "expected"),
    [
        (Bold("x"), "**x**"),
        (Italic("x"), "*x*"),
        (Strike("x"), "~~x~~"),
        (Code("x"), "`x`"),
        (Text("x"), "x"),
        (Link("text", "https://example.com"), "[text](https://example.com)"),
        (Image("alt", "img.png"), "![alt](img.png)"),
    ],
)
def test_render(element, expected):
    assert str(element) == expected
    assert f"{element}" == expected


@pytest.mark.parametrize("element", [Bold, Italic, Strike])
def test_empty_emphasis_renders_nothing(element, to_html):
    assert str(element("")) == ""
    assert str(element("  ")) == "  "
    assert "<hr" not in to_html(f"a {element('')} b")


@pytest.mark.parametrize(("element", "marker"), [(Bold, "**"), (Italic, "*"), (Strike, "~~")])
def test_surrounding_whitespace_stays_outside_the_markers(element, marker):
    assert str(element(" x y ")) == f" {marker}x y{marker} "


@pytest.mark.parametrize(
    ("element", "tags"),
    [
        (Bold(Italic("x")), ["<strong>", "<em>"]),
        (Italic(Bold("x")), ["<strong>", "<em>"]),
        (Bold(Strike("x")), ["<strong>", "<s>"]),
        (Bold(Code("x")), ["<strong>", "<code>"]),
        (Bold(Link("x", "https://example.com")), ["<strong>", "<a "]),
        (Link(Bold("x"), "https://example.com"), ["<strong>", "<a "]),
        (Link(Image("logo", "logo.png"), "https://example.com"), ["<a ", "<img"]),
    ],
)
def test_nesting(element, tags, to_html):
    rendered = to_html(str(element))
    for tag in tags:
        assert tag in rendered


@pytest.mark.parametrize(
    ("element", "expected"),
    [
        (Bold(Bold("x")), "**x**"),
        (Italic(Italic("x")), "*x*"),
        (Strike(Strike("x")), "~~x~~"),
        (Italic(Bold(Italic("x"))), "***x***"),
        (Strike(Bold(Strike("x"))), "~~**x**~~"),
    ],
)
def test_repeating_a_style_adds_nothing(element, expected):
    assert str(element) == expected


def test_text_ending_in_a_bang_does_not_turn_a_link_into_an_image(to_html):
    assert to_html(f"{Text('Hi!')}{Link('x', 'u')}") == '<p>Hi!<a href="u">x</a></p>'


def test_empty_code_renders_nothing():
    assert str(Code("")) == ""


def test_nested_elements_inside_an_f_string(to_html):
    line = f"{Bold('Build')} {Code('a65cb8b')} on {Italic('master')}: {Link(Bold('run'), 'https://ci.example/1')}"
    assert line == "**Build** `a65cb8b` on *master*: [**run**](https://ci.example/1)"
    assert to_html(line) == (
        "<p><strong>Build</strong> <code>a65cb8b</code> on <em>master</em>: "
        '<a href="https://ci.example/1"><strong>run</strong></a></p>'
    )


def test_plain_strings_are_markdown():
    assert str(Bold("a *b*")) == "**a *b***"


@pytest.mark.parametrize("name", ["test_*_slow", "a|b", "[draft]", "<T>", "# 1", "~tmp~", "&amp;", "`x`"])
def test_text_renders_data_literally(name, to_text):
    assert to_text(str(Bold(Text(name)))) == name
    assert to_text(f"Test: {Text(name)}") == f"Test: {name}"


@pytest.mark.parametrize("name", ["version 1.9.2", "snake_case_name", "C#", "https://example.com/a_b", "well-known"])
def test_text_adds_no_backslashes_to_ordinary_text(name):
    assert str(Text(name)) == name


def test_text_accepts_any_value():
    assert str(Text(42)) == "42"
    assert str(Text(None)) == "None"


def test_text_in_a_link_label(to_html):
    assert str(Link(Text("[draft] notes"), "notes.md")) == r"[\[draft\] notes](notes.md)"
    assert to_html(str(Link(Text("[draft] notes"), "notes.md"))) == '<p><a href="notes.md">[draft] notes</a></p>'


@pytest.mark.parametrize("code", ["a`b", "``", "`start", "end`", "*not emphasis*", "a|b"])
def test_code_shows_code_exactly(code, to_html):
    import html

    rendered = to_html(str(Code(code)))
    assert html.unescape(rendered.removeprefix("<p><code>").removesuffix("</code></p>")) == code


def test_code_accepts_any_value():
    assert str(Code(3.14)) == "`3.14`"


def test_link_and_image_titles():
    assert str(Link("x", "https://example.com", title='Say "hi"')) == '[x](https://example.com "Say \\"hi\\"")'
    assert str(Image("alt", "a.png", title="Logo")) == '![alt](a.png "Logo")'


def test_link_and_image_urls_with_spaces(to_html):
    assert str(Link("x", "my file.md")) == "[x](<my file.md>)"
    assert to_html(str(Image("alt", "my image.png"))) == '<p><img src="my%20image.png" alt="alt" /></p>'


@pytest.mark.parametrize(
    ("size", "expected"),
    [
        ({"width": 300}, '<img src="a.png" alt="alt" width="300">'),
        ({"height": 200}, '<img src="a.png" alt="alt" height="200">'),
        ({"width": "50%", "height": 200}, '<img src="a.png" alt="alt" width="50%" height="200">'),
    ],
)
def test_image_size(size, expected, to_html):
    assert str(Image("alt", "a.png", **size)) == expected
    assert expected in to_html(f"Logo: {Image('alt', 'a.png', **size)}")


def test_image_with_a_size_is_escaped(to_html):
    image = Image(Text('"a" <b> & *c*\n\nd'), 'my "a"&<b>.png', title='Say "hi"\n\n& go', width='1"')
    expected = (
        '<img src="my &quot;a&quot;&amp;&lt;b&gt;.png" alt="&quot;a&quot; &lt;b&gt; &amp; *c* d" '
        'title="Say &quot;hi&quot; &amp; go" width="1&quot;">'
    )
    assert str(image) == expected
    assert to_html(f"a {image}") == f"<p>a {expected}</p>"


def test_alternative_text_of_an_image_with_a_size_is_plain_text():
    assert str(Image(Bold("a"), "a.png")) == "![**a**](a.png)"
    assert str(Image(Bold("a"), "a.png", width=1)) == '<img src="a.png" alt="a" width="1">'


def test_format_spec_applies_to_the_markdown():
    assert f"[{Bold('x'):>7}]" == "[  **x**]"


def test_concatenation_with_strings_and_elements():
    assert "a " + Bold("b") == "a **b**"
    assert Bold("a") + " b" == "**a** b"
    assert Bold("a") + Italic("b") == "**a***b*"


def test_concatenation_with_other_types_raises():
    with pytest.raises(TypeError):
        Bold("a") + 1  # type: ignore[operator]
    with pytest.raises(TypeError):
        1 + Bold("a")  # type: ignore[operator]


def test_elements_are_immutable_values():
    element = Bold("x")
    with pytest.raises(dataclasses.FrozenInstanceError):
        element.content = "y"  # type: ignore[misc]
    assert element == Bold("x")
    assert len({Bold("x"), Bold("x"), Italic("x")}) == 2


def test_third_party_inline_element():
    @dataclasses.dataclass(frozen=True)
    class Kbd(InlineElement):
        key: str

        def __str__(self) -> str:
            return f"<kbd>{self.key}</kbd>"

    assert f"Press {Kbd('Ctrl')} + {Bold(Kbd('C'))}" == "Press <kbd>Ctrl</kbd> + **<kbd>C</kbd>**"


def test_inline_element_is_abstract():
    with pytest.raises(TypeError):
        InlineElement()  # type: ignore[abstract]
