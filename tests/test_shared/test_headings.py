import pytest
from markdown_it import MarkdownIt

from mdutils._shared.headings import find_headings

_PARSER = MarkdownIt("commonmark").enable("table")

CASES = {
    "levels": "# a\n## b\n###### c\n####### d\n#e\n#",
    "closing marks": "# a #\n## b ##  \n# c#\n# d \\#",
    "indentation": "   # a\n    # code\n\t# code",
    "underlined": "a\n===\n\nb\nc\n-\n\n---\n\n===",
    "after a paragraph": "text\n# a\ntext\n    # b\n---",
    "fences": "```sh\n# a\n```\n# b\n~~~\n```\n# c\n~~~\n# d",
    "longer fence": "````\n```\n# a\n````\n# b",
    "not a fence": "``` a`b\n# c",
    "unclosed fence": "# a\n```\n# b",
    "lists": "- a\n\n  # b\n\n  ```\n  # c\n  ```\n\n# d",
    "code in the first line of an item": "- ```\n  # a\n  ```\n\n# b",
    "underline after a list": "- a\n---\n1. b\n===\n\n# c",
    "numbers in a paragraph": "text\n2. b\n---",
    "wide items": "10.  a\n\n     # b\n\n    c\n---",
    "empty item": "-\n\n  # a",
    "quotes": "> # a\n> text\nmore\n---\n# b",
    "comments": "<!-- a\n# b\n\n# c -->\n# d\n<!-- e -->\n# f",
    "html": "<details>\n# a\n\n# b\n\n</details>\n\n<pre>\n\n# c\n</pre>\n# d",
    "html tag alone": "<a href='x'>\n# a\n\ntext\n<b>\n# c",
    "table": "| a |\n| --- |\n| # b |\n\n# c",
    "definitions": "[a]: b\n---\n# c",
    "dividers": "* * *\ntext\n***\n- - -\n# a",
    "nothing": "",
}


@pytest.mark.parametrize("markdown", CASES.values(), ids=CASES)
def test_finds_the_same_headings_as_a_parser(markdown):
    tokens = _PARSER.parse(markdown)
    expected = [
        (int(token.tag[1]), " ".join(tokens[index + 1].content.split()), *token.map)
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.level == 0
    ]
    found = find_headings(markdown.split("\n"))
    assert [(heading.level, heading.title, heading.start, heading.end) for heading in found] == expected


def test_metadata_at_the_start_is_not_a_heading():
    lines = ["---", "title: a", "# comment", "---", "# b"]
    assert [heading.title for heading in find_headings(lines)] == ["b"]


def test_a_divider_at_the_start_is_not_metadata():
    assert [heading.title for heading in find_headings(["---", "# a", "---"])] == ["a"]
