# Python
#
# This module implements tests for the GitHub-style header anchors.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2018 Dídac Coll

import doctest
from unittest import TestCase

from mdutils._shared import anchors
from mdutils._shared.anchors import slugify


class TestSlugify(TestCase):
    def test_lowercases_and_turns_spaces_into_dashes(self):
        self.assertEqual(slugify("Results Tests"), "results-tests")

    def test_keeps_unicode_letters(self):
        self.assertEqual(slugify("Café"), "café")
        self.assertEqual(slugify("Привет non-latin 你好"), "привет-non-latin-你好")

    def test_removes_punctuation_and_symbols(self):
        self.assertEqual(slugify("C++ & Rust!"), "c--rust")
        self.assertEqual(slugify("heading with a period.txt"), "heading-with-a-periodtxt")
        self.assertEqual(slugify("apostrophe’s should be trimmed"), "apostrophes-should-be-trimmed")
        self.assertEqual(slugify("en–dash"), "endash")
        self.assertEqual(slugify("😄 unicode emoji"), "-unicode-emoji")

    def test_keeps_dashes_and_underscores(self):
        self.assertEqual(slugify("heading with a - dash"), "heading-with-a---dash")
        self.assertEqual(slugify("heading with an _ underscore"), "heading-with-an-_-underscore")

    def test_without_occurrences_the_same_title_gives_the_same_anchor(self):
        self.assertEqual(slugify("Intro"), "intro")
        self.assertEqual(slugify("Intro"), "intro")

    def test_duplicates_get_a_number(self):
        occurrences = {}
        titles = ["echo", "echo", "echo 1", "echo-1", "echo"]

        self.assertEqual(
            [slugify(title, occurrences) for title in titles],
            ["echo", "echo-1", "echo-1-1", "echo-1-2", "echo-2"],
        )

    def test_docstring_examples(self):
        self.assertEqual(doctest.testmod(anchors).failed, 0)
