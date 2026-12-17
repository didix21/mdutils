# Python
#
# This module implements tests for TableOfContents class.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2018 Dídac Coll

from unittest import TestCase
from mdutils.tools.TableOfContents import TableOfContents

__author__ = "didix21"
__project__ = "MdUtils"


class TestTableOfContents(TestCase):
    def test_create_table_of_contents(self):
        array_of_contents = [
            "Results Tests",
            [],
            "Test Details",
            ["Test 1", [], "Test 2", [], "Test 3", [], "Test 4", []],
        ]
        expects = (
            "\n* [Results Tests](#results-tests)\n"
            "* [Test Details](#test-details)\n\t"
            "* [Test 1](#test-1)\n\t"
            "* [Test 2](#test-2)\n\t"
            "* [Test 3](#test-3)\n\t"
            "* [Test 4](#test-4)\n"
        )

        table_of_contents = TableOfContents()
        self.assertEqual(
            table_of_contents.create_table_of_contents(array_of_contents, depth=2),
            expects,
        )

    def test_table_of_contents_with_colon(self):
        array_of_contents = ["My header: 1"]
        expects = "\n* [My header: 1](#my-header-1)\n"

        self.assertEqual(
            TableOfContents().create_table_of_contents(array_of_contents), expects
        )

    def test_table_of_contents_with_dot(self):
        array_of_contents = ["My.header 1.1"]
        expects = "\n* [My.header 1.1](#myheader-11)\n"

        self.assertEqual(
            TableOfContents().create_table_of_contents(array_of_contents), expects
        )

    def test_table_of_contents_with_back_slash(self):
        array_of_contents = [r"My\header 1"]
        expects = "\n* [My\\header 1](#myheader-1)\n"

        self.assertEqual(
            TableOfContents().create_table_of_contents(array_of_contents), expects
        )

    def test_table_of_contents_with_hyphen(self):
        array_of_contents = ["My-header-1 pop"]
        expects = "\n* [My-header-1 pop](#my-header-1-pop)\n"

        self.assertEqual(
            TableOfContents().create_table_of_contents(array_of_contents), expects
        )

    def test_headers_with_levels_match_nested_format(self):
        headers = [
            (1, "Results Tests"),
            (1, "Test Details"),
            (2, "Test 1"),
            (2, "Test 2"),
        ]
        nested = ["Results Tests", [], "Test Details", ["Test 1", [], "Test 2", []]]

        for depth in (1, 2):
            self.assertEqual(
                TableOfContents().create_table_of_contents(nested, depth=depth),
                TableOfContents().create_table_of_contents(headers, depth=depth),
            )

    def test_headers_without_level_1_are_top_level(self):
        headers = [(2, "Intro"), (2, "Usage")]
        expects = "\n* [Intro](#intro)\n* [Usage](#usage)\n"

        self.assertEqual(TableOfContents().create_table_of_contents(headers), expects)

    def test_skipped_level_nests_under_closest_parent(self):
        headers = [(1, "A"), (3, "C"), (2, "B")]
        expects = "\n* [A](#a)\n\t* [C](#c)\n\t* [B](#b)\n"

        self.assertEqual(
            TableOfContents().create_table_of_contents(headers, depth=3), expects
        )

    def test_depth_counts_from_shallowest_header(self):
        headers = [(2, "Install"), (3, "Pip"), (4, "Wheel"), (2, "Usage")]

        self.assertEqual(
            "\n* [Install](#install)\n* [Usage](#usage)\n",
            TableOfContents().create_table_of_contents(headers, depth=1),
        )
        self.assertEqual(
            "\n* [Install](#install)\n\t* [Pip](#pip)\n* [Usage](#usage)\n",
            TableOfContents().create_table_of_contents(headers, depth=2),
        )

    def test_anchors_keep_unicode_letters_and_number_duplicates(self):
        headers = [(1, "Café"), (1, "Intro"), (1, "Intro")]
        expects = "\n* [Café](#café)\n* [Intro](#intro)\n* [Intro](#intro-1)\n"

        self.assertEqual(TableOfContents().create_table_of_contents(headers), expects)

    def test_nested_list_anchors_number_duplicates(self):
        array_of_contents = ["Install", ["Notes", []], "Usage", ["Notes", []]]
        expects = (
            "\n* [Install](#install)\n\t* [Notes](#notes)\n"
            "* [Usage](#usage)\n\t* [Notes](#notes-1)\n"
        )

        self.assertEqual(
            TableOfContents().create_table_of_contents(array_of_contents, depth=2), expects
        )

    def test_headers_below_depth_still_take_their_anchor(self):
        headers = [(1, "Setup"), (2, "Notes"), (1, "Notes")]
        nested = ["Setup", ["Notes", []], "Notes", []]
        expects = "\n* [Setup](#setup)\n* [Notes](#notes-1)\n"

        self.assertEqual(TableOfContents().create_table_of_contents(headers, depth=1), expects)
        self.assertEqual(TableOfContents().create_table_of_contents(nested, depth=1), expects)

    def test_anchors_are_new_for_each_table(self):
        toc = TableOfContents()
        headers = [(1, "Intro")]

        self.assertEqual(toc.create_table_of_contents(headers), "\n* [Intro](#intro)\n")
        self.assertEqual(toc.create_table_of_contents(headers), "\n* [Intro](#intro)\n")

    def test_unlisted_headers_take_their_anchor_without_being_listed(self):
        headers = [(1, "Notes", False), (2, "Setup"), (2, "Notes"), (3, "Details")]
        expects = "\n* [Setup](#setup)\n* [Notes](#notes-1)\n\t* [Details](#details)\n"

        self.assertEqual(TableOfContents().create_table_of_contents(headers, depth=2), expects)

    def test_only_unlisted_headers_give_an_empty_table(self):
        self.assertEqual(TableOfContents().create_table_of_contents([(1, "Intro", False)]), "\n")
