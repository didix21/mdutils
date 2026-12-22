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

See the RFC in https://github.com/didix21/mdutils/issues/159. This package is new in 2.0 and is built in steps: it
contains the inline elements, the document, sections and paragraphs so far.
"""

from mdutils.elements.context import RenderContext, StateKey
from mdutils.elements.core import Block, Container, detached
from mdutils.elements.document import Document
from mdutils.elements.inline import Bold, Code, Image, InlineElement, Italic, Link, Strike, Text, render_inline
from mdutils.elements.structure import Section
from mdutils.elements.text import Paragraph

__all__ = [
    "Block",
    "Bold",
    "Code",
    "Container",
    "Document",
    "Image",
    "InlineElement",
    "Italic",
    "Link",
    "Paragraph",
    "RenderContext",
    "Section",
    "StateKey",
    "Strike",
    "Text",
    "detached",
    "render_inline",
]
