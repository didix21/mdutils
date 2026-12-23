# Python
#
# This module renders single elements for MdUtils.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Render an element into text that isn't a :class:`~mdutils.elements.Document`. Private: ``MdUtils.add()`` uses it."""

from mdutils._shared.visible_text import remove_links
from mdutils.elements.context import RenderContext, Rendering
from mdutils.elements.core import Block, Container, detached
from mdutils.elements.structure import HEADINGS, USED_ANCHORS
from mdutils.errors import NestingError

__all__ = ["render_element"]


def render_element(element: Block, level: int, anchors: dict[str, int]) -> tuple[str, list[tuple[int, str, bool]]]:
    """Render ``element`` with its outermost sections at heading ``level``.

    Args:
        element: The element to render.
        level: Heading level of the sections that aren't inside another one.
        anchors: The anchors already used in the text. The ones of the element are added to it.

    Returns:
        The Markdown, and its headings in order as ``(level, title, listed)``.

    Raises:
        TypeError: If it isn't a block.
        NestingError: If it is already in another element, or it can't be on its own, such as an ``Item``.
    """
    if not isinstance(element, Block):
        raise TypeError(f"Only blocks can be added, not {type(element).__name__}. Put text in a Paragraph.")
    name = type(element).__name__
    with detached():
        anywhere = Container()
    if not element.fits_in(anywhere):
        raise NestingError(f"This {name} can't be added on its own. Add a Section or another block instead.")
    if element._parent is not None:
        raise NestingError(
            f"This {name} is already in a {type(element._parent).__name__}. Add the outermost element, or create this "
            "one outside any other."
        )
    rendering = Rendering(element, {USED_ANCHORS: anchors})
    ctx = RenderContext(rendering, level - 1)
    # Not ctx.render(), which would repeat the element in the path of an error.
    text = rendering.finish(element.render(ctx).strip("\n"))
    headings = [
        (heading.level, remove_links(rendering.finish(heading.title)), heading.toc) for heading in ctx.state(HEADINGS)
    ]
    return text, headings
