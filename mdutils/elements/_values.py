# Python
#
# This module implements the values that lists and tables accept.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Values in lists and tables."""

from mdutils.elements.context import RenderContext
from mdutils.elements.core import Block
from mdutils.elements.inline import InlineElement, render_inline


def check_value(value: object) -> None:
    if isinstance(value, Block):
        raise TypeError(f"A {type(value).__name__} is a block: use strings, inline elements or other values here.")


def render_value(value: object, ctx: RenderContext) -> str:
    """Render inline content, or any other value as its ``str()``."""
    return render_inline(value if isinstance(value, InlineElement) else str(value), ctx)
