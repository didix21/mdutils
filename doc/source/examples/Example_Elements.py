# Python
#
# This file implements an example of mdutils.elements. Example_Python.py is the same tour with MdUtils.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

import inspect
import textwrap

from mdutils.elements import (
    Alert,
    Aligned,
    Bold,
    BulletList,
    Code,
    CodeBlock,
    Details,
    Document,
    Image,
    Italic,
    Item,
    Link,
    NumberedList,
    Paragraph,
    Quote,
    Section,
    Strike,
    Table,
    TableOfContents,
    TaskList,
    Text,
)

URL = "https://github.com/didix21/mdutils"
TREES = "../images/photo-of-snow-covered-trees.jpg"
SUNSET = "../images/sunset.jpg"


def show(example):
    """Add the code of a function, and then what it creates.

    It is a component: a plain function whose elements attach to the block that is open where it's called.
    """
    _, body = inspect.getsource(example).split("\n", 1)
    CodeBlock(textwrap.dedent(body).rstrip(), language="python")
    example()


# ------------------------------------------------------ Examples ------------------------------------------------------


def sections():
    with Section("A section", toc=False):
        Paragraph("Its level comes from how deep it is.")
        with Section("A section inside it"):
            Paragraph("So this one is one level deeper.")


def paragraphs():
    Paragraph("A paragraph is Markdown, so you can write **bold** or `code` in it.")
    Paragraph(f"Or use elements: {Bold('bold')}, {Italic('italic')}, {Strike('removed')} and {Code('code')}.")
    Paragraph(f"""
        A long text can be triple-quoted. Its indentation is removed.

        A blank line starts another paragraph, with {Bold(Italic('bold and italic'))} text.
    """)


def data():
    name = "test_*_slow"
    Paragraph(f"{Text(name)} shows the asterisk, instead of starting italic text.")


def tables():
    rows = [[f"Item {x}", f"Description of item {x}", x] for x in range(3)]
    Table(["Item", "Description", "Data"], rows, align=["left", "center", "right"])


def links():
    BulletList([
        f"A link: {Link('mdutils', URL)}",
        f"In bold: {Bold(Link('mdutils', URL))}",
        f"As code: {Link(Code('mdutils'), URL)}",
        f"With a title: {Link('mdutils', URL, title='The project on GitHub')}",
    ])


def bullet_lists():
    BulletList(["Item 1", "Item 2", ["Item 2.1", "Item 2.2", ["Item 2.2.1"]], "Item 3"])


def numbered_lists():
    NumberedList(["Item 1", "Item 2", ["Item 2.1", "Item 2.2"], "Item 3"])


def task_lists():
    TaskList(["To do", ("Done", True), ["Also to do", ("Also done", True)]])


def items():
    with NumberedList():
        with Item("Install it:"):
            CodeBlock("pip install mdutils", language="bash")
        with Item("Then:"):
            BulletList(["Import it.", "Run it."])
        Item("Done.")


def images():
    Paragraph(Image("Snow trees", TREES))


def image_sizes():
    with Aligned("center"):
        Paragraph(Image("Sunset", SUNSET, width=300, height=200))


def boxes():
    with Quote():
        Paragraph("Simple is better than complex.")
    with Alert("tip"):
        Paragraph("GitHub shows alerts with a color and an icon.")
    with Details("Click to see the log"):
        CodeBlock("ok", language="text")


# ------------------------------------------------------ Document ------------------------------------------------------

with Document(title="mdutils.elements Example") as doc:
    Paragraph(f"""
        This document was created with {Code('mdutils.elements')}. Every example shows its code first, and then what
        the code creates.
    """)
    # It is placed here, and filled in when the document is complete.
    TableOfContents(depth=2)

    with Section("Create a document"):
        Paragraph("Create elements inside the `with` of a document, and write it at the end:")
        CodeBlock("""
            from mdutils.elements import Document, Paragraph

            with Document(title="Report") as doc:
                Paragraph("All good.")

            doc.write("report.md")
        """, language="python")

    with Section("Sections"):
        show(sections)

    with Section("Text"):
        with Section("Paragraphs"):
            show(paragraphs)
        with Section("Text you don't control"):
            show(data)

    with Section("Tables"):
        show(tables)

    with Section("Links"):
        show(links)

    with Section("Lists"):
        with Section("Bullet lists"):
            show(bullet_lists)
        with Section("Numbered lists"):
            show(numbered_lists)
        with Section("Task lists"):
            show(task_lists)
        with Section("Blocks and other lists in an item"):
            show(items)

    with Section("Images"):
        show(images)
        with Section("Size and alignment"):
            show(image_sizes)

    with Section("Quotes, alerts and details"):
        show(boxes)

doc.write("Example_Elements.md")
