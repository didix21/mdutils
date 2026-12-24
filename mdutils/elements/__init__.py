"""Build Markdown documents from element classes.

>>> from mdutils.elements import Bold, Document, Paragraph, Section
>>> with Document(title="Nightly report") as doc:
...     with Section("Summary"):
...         text = Paragraph(f"Result: {Bold('pass')}")
>>> print(doc)
# Nightly report
<BLANKLINE>
## Summary
<BLANKLINE>
Result: **pass**

See the RFC in https://github.com/didix21/mdutils/issues/159. This package is new in 2.0.
"""

from mdutils.elements._alignment import Align
from mdutils.elements.context import FLAVOR, RenderContext, StateKey
from mdutils.elements.core import Block, Container, detached
from mdutils.elements.document import Document
from mdutils.elements.inline import Bold, Code, Image, InlineElement, Italic, Link, Strike, Text, render_inline
from mdutils.elements.lists import BulletList, Item, NumberedList, TaskList
from mdutils.elements.markdown import Markdown
from mdutils.elements.structure import (
    HEADINGS,
    Alert,
    Aligned,
    Details,
    Heading,
    Quote,
    Section,
    TableOfContents,
)
from mdutils.elements.table import Table
from mdutils.elements.text import CodeBlock, Divider, Paragraph

__all__ = [
    "Alert",
    "Align",
    "Aligned",
    "Block",
    "Bold",
    "BulletList",
    "Code",
    "CodeBlock",
    "Container",
    "Details",
    "Divider",
    "Document",
    "FLAVOR",
    "HEADINGS",
    "Heading",
    "Image",
    "InlineElement",
    "Italic",
    "Item",
    "Link",
    "Markdown",
    "NumberedList",
    "Paragraph",
    "Quote",
    "RenderContext",
    "Section",
    "StateKey",
    "Strike",
    "Table",
    "TableOfContents",
    "TaskList",
    "Text",
    "detached",
    "render_inline",
]
