"""Build Markdown documents from element classes.

See the RFC in https://github.com/didix21/mdutils/issues/159. This package is new in 2.0 and is built in steps: it
contains the inline elements so far.
"""

from mdutils.elements.inline import Bold, Code, Image, InlineElement, Italic, Link, Strike, Text

__all__ = ["Bold", "Code", "Image", "InlineElement", "Italic", "Link", "Strike", "Text"]
