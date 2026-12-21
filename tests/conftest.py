import html
import re
from collections.abc import Callable

import pytest
from markdown_it import MarkdownIt

# CommonMark with the GitHub Flavored Markdown extensions that mdutils output relies on.
_PARSER = MarkdownIt("commonmark").enable(["table", "strikethrough"])


def _to_html(markdown: str) -> str:
    return _PARSER.render(markdown).strip()


def _to_text(markdown: str) -> str:
    """Render ``markdown`` and return the text a reader sees, without tags."""
    return html.unescape(re.sub(r"<[^>]+>", "", _to_html(markdown)))


@pytest.fixture
def to_html() -> Callable[[str], str]:
    return _to_html


@pytest.fixture
def to_text() -> Callable[[str], str]:
    return _to_text
