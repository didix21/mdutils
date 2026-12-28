import html
from dataclasses import dataclass

import pytest

from mdutils import Align
from mdutils.elements import (
    HEADINGS,
    Alert,
    Aligned,
    Block,
    Bold,
    BulletList,
    Code,
    CodeBlock,
    Details,
    Divider,
    Document,
    Image,
    InlineElement,
    Link,
    Paragraph,
    Quote,
    Section,
    TableOfContents,
    Text,
    detached,
)


@dataclass(frozen=True)
class SectionLink(InlineElement):
    """A cross-reference, written like an element from another package."""

    section: Section

    def __str__(self):
        return str(self.section.title)

    def render(self, ctx):
        def fill():
            heading = next(item for item in ctx.state(HEADINGS) if item.element is self.section)
            return f"[{heading.title}](#{heading.anchor})"

        return ctx.defer(fill)


class Later(Block):
    def __init__(self, text):
        self.text = text

    def render(self, ctx):
        return ctx.defer(lambda: self.text)


def test_table_of_contents_lists_the_sections_in_order():
    with Document(title="T") as doc:
        TableOfContents()
        with Section("One"):
            Section("Deep")
        Section("Two")
    assert str(doc).split("\n\n")[1] == "- [One](#one)\n  - [Deep](#deep)\n- [Two](#two)"
    assert str(doc) == str(doc)


def test_table_of_contents_depth():
    with Document() as doc:
        TableOfContents(depth=1)
        with Section("One"):
            Section("Deep")
    assert str(doc).startswith("- [One](#one)\n\n# One")
    with pytest.raises(ValueError, match="1 or more"):
        TableOfContents(depth=0)


def test_an_empty_table_of_contents_is_left_out():
    with Document(title="T") as doc:
        TableOfContents()
        Paragraph("a")
    assert str(doc) == "# T\n\na"


def test_repeated_titles_get_the_anchors_of_github():
    with Document(title="Log") as doc:
        TableOfContents()
        with Section("Log", toc=False):
            Section("Log")
        with Section("Log"):
            Section("Log")
    assert str(doc).split("\n\n")[1] == "- [Log](#log-3)\n  - [Log](#log-4)"


@pytest.mark.parametrize(
    ("title", "entry"),
    [
        (Bold("a b"), "[**a b**](#a-b)"),
        (Code("a_b()"), "[`a_b()`](#a_b)"),
        (Link("log", "https://ci.example/1"), "[log](#log)"),
        (Link("Docs", "https://example.com/a(b(c))"), "[Docs](#docs)"),
        (Text("test_*_x"), r"[test\_\*\_x](#test__x)"),
        ("_x_", "[_x_](#x)"),
        ("Café & más", "[Café & más](#café--más)"),
    ],
)
def test_titles_with_formatting(title, entry, to_html):
    with Document() as doc:
        TableOfContents()
        Section(title)
    contents = str(doc).split("\n\n")[0]
    assert contents == f"- {entry}"
    assert to_html(contents).count("<a ") == 1


def test_a_cross_reference_to_a_section():
    target = Section("Log")
    with Document() as doc:
        Section("Log")
        Paragraph("See ", SectionLink(target), " or ", Bold(SectionLink(target)), ".")
        BulletList([SectionLink(target)])
    doc.add(target)
    assert "See [Log](#log-1) or **[Log](#log-1)**." in str(doc)
    assert "- [Log](#log-1)" in str(doc)


def test_quote(to_html):
    with Document() as doc:
        with Quote():
            Paragraph("a\nb")
            with Quote():
                Paragraph("c")
            CodeBlock("x\n\ny")
    assert str(doc) == "> a\n> b\n>\n> > c\n>\n> ```\n> x\n>\n> y\n> ```"
    assert to_html(str(doc)).count("<blockquote>") == 2


def test_empty_containers():
    with Document() as doc:
        Quote()
        Alert("note")
        Paragraph("a")
        Details("s")
    assert str(doc) == "a\n\n<details>\n<summary>s</summary>\n\n</details>"


def test_alert_in_each_flavor():
    def build(**options):
        with Document(**options) as doc:
            with Alert("tip"):
                Paragraph("a")
                Paragraph("b")
        return str(doc)

    assert build() == build(flavor="github") == "> [!TIP]\n> a\n>\n> b"
    assert build(flavor="commonmark") == "> **Tip**\n>\n> a\n>\n> b"


def test_wrong_kind_and_flavor():
    with pytest.raises(ValueError, match="note, tip"):
        Alert("danger")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="github, commonmark"):
        Document(flavor="gitlab")  # type: ignore[arg-type]


def test_details(to_html):
    with Document() as doc:
        with Details("a < b\n\n& c", open=True):
            Paragraph("**x**")
    assert str(doc) == "<details open>\n<summary>a &lt; b &amp; c</summary>\n\n**x**\n\n</details>"
    assert "<p><strong>x</strong></p>" in to_html(str(doc))


@pytest.mark.parametrize("align", ["left", "center", "right", Align.CENTER])
def test_aligned(align, to_html):
    with Document() as doc:
        with Aligned(align):
            Paragraph(Image("a", "a.png"))
            Paragraph("**x**")
    name = str.lower(align)
    assert str(doc) == f'<div align="{name}">\n\n![a](a.png)\n\n**x**\n\n</div>'
    assert '<p><img src="a.png" alt="a" /></p>\n<p><strong>x</strong></p>' in to_html(str(doc))


def test_empty_or_wrong_aligned():
    with Document() as doc:
        Aligned("center")
    assert str(doc) == ""
    with pytest.raises(ValueError, match="'left', 'center' or 'right'"):
        Aligned("middle")


def test_divider(to_html):
    with Document() as doc:
        Divider()
        Paragraph("a")
        Divider()
    assert to_html(str(doc)) == "<hr />\n<p>a</p>\n<hr />"


@pytest.mark.parametrize("code", ["x", "  indented\n    more", "```\nx\n```", "a\n\nb", "\tx", ""])
def test_code_block_shows_code_exactly(code, to_html):
    with Document() as doc:
        CodeBlock(code, language="text")
    text = html.unescape(to_html(str(doc))).removeprefix('<pre><code class="language-text">')
    assert text.removesuffix("</code></pre>").removesuffix("\n") == code


def test_code_block_cleans_triple_quoted_strings():
    with Document() as doc:
        CodeBlock("""
            if x:
                y()

        """)
    assert str(doc) == "```\nif x:\n    y()\n```"
    with pytest.raises(ValueError, match="language"):
        CodeBlock("x", language="a`b")


def test_deferred_lines_stay_inside_quotes():
    with Document() as doc:
        with Quote():
            Paragraph("Contents:")
            TableOfContents()
            with Quote():
                Later("x\n\ny")
            Paragraph("end")
        Section("A")
        Section("B")
    assert str(doc).split("\n\n")[0] == ("> Contents:\n>\n> - [A](#a)\n> - [B](#b)\n>\n> > x\n> >\n> > y\n>\n> end")


def test_deferred_lines_stay_inside_list_items():
    class Lines(InlineElement):
        def __str__(self):
            return ""

        def render(self, ctx):
            return ctx.defer(lambda: "x\ny")

    with Document() as doc:
        BulletList([Lines(), ["a", [Lines()]]])
    assert str(doc) == "- x\n  y\n  - a\n    - x\n      y"


@pytest.mark.parametrize("position", [0, 1, 2])
def test_empty_deferred_blocks_leave_no_gap_inside_quotes(position):
    blocks = [Paragraph("a"), Paragraph("b")]
    blocks[position:position] = [Later(""), Later("")]
    quote = Quote()
    for block in blocks:
        quote.add(block)
    doc = Document()
    doc.add(Paragraph("before"))
    doc.add(quote)
    doc.add(Paragraph("after"))
    assert str(doc) == "before\n\n> a\n>\n> b\n\nafter"


@pytest.mark.parametrize("text", ["a **b**", Bold("a"), "\n    a\n    b\n"])
@pytest.mark.parametrize("build", [Quote, lambda *text: Alert("tip", *text)])
def test_text_is_the_first_paragraph(build, text):
    with Document() as short:
        with build(text):
            Paragraph("last")
    with Document() as long:
        with build():
            Paragraph(text)
            Paragraph("last")
    assert str(short) == str(long)


@pytest.mark.parametrize("build", [Quote, lambda text: Alert("tip", text)])
def test_wrong_or_empty_text(build):
    with Document() as doc:
        build("")
        with pytest.raises(TypeError, match="not int"):
            build(1)
        with detached():
            inner = Paragraph("x")
        with pytest.raises(TypeError, match="not Paragraph"):
            build(inner)
    assert str(doc) == ""
