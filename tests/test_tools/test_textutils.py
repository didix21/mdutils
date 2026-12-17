# Python
#
# This module implements tests for TextUtils class.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2018 Dídac Coll

from unittest import TestCase
from mdutils.tools.TextUtils import Align, TextUtils

__author__ = "didix21"
__project__ = "MdUtils"


class TestTextUtils(TestCase):
    def test_bold(self):
        expects = "**Bold Example**"
        self.assertEqual(expects, TextUtils.bold("Bold Example"))

    def test_italics(self):
        expects = "*Italics Example*"
        self.assertEqual(expects, TextUtils.italics("Italics Example"))

    def test_inline_code(self):
        expects = "``Inline Code Example``"
        self.assertEqual(expects, TextUtils.inline_code("Inline Code Example"))

    def test_inline_code_with_backticks(self):
        # the delimiter is longer than any backtick run inside the text
        self.assertEqual("```a``b```", TextUtils.inline_code("a``b"))
        # a leading or trailing backtick is separated from the delimiter by a space
        self.assertEqual("`` `x ``", TextUtils.inline_code("`x"))
        # a text that is only a backtick
        self.assertEqual("`` ` ``", TextUtils.inline_code("`"))

    def test_center_text(self):
        expects = "<center>Text Center Alignment Example</center>"
        self.assertEqual(
            expects, TextUtils.center_text("Text Center Alignment Example")
        )

    def test_text_color(self):
        expects = '<font color="red">Red Color Example</font>'
        self.assertEqual(expects, TextUtils.text_color("Red Color Example", "red"))

    def test_text_external_link(self):
        text = "Text Example"
        link = "https://link.example.org"
        expects = "[" + text + "](" + link + ")"
        self.assertEqual(expects, TextUtils.text_external_link(text, link))

    def test_insert_code(self):
        code = (
            "mdFile.new_header(level=1, title='Atx Header 1')\n"
            "mdFile.new_header(level=2, title='Atx Header 2')\n"
            "mdFile.new_header(level=3, title='Atx Header 3')\n"
            "mdFile.new_header(level=4, title='Atx Header 4')\n"
            "mdFile.new_header(level=5, title='Atx Header 5')\n"
            "mdFile.new_header(level=6, title='Atx Header 6')\n"
        )
        expects = "```\n" + code + "\n```"
        self.assertEqual(TextUtils.insert_code(code), expects)
        language = "python"
        expects = "```" + language + "\n" + code + "\n```"
        self.assertEqual(expects, TextUtils.insert_code(code, language))

    def test_insert_code_containing_a_fence(self):
        code = "Example:\n```\nprint(1)\n```"
        expects = "````md\n" + code + "\n````"
        self.assertEqual(expects, TextUtils.insert_code(code, "md"))

    def test_text_format(self):
        color = "red"
        text = "Text Format"
        text_color_center_c = TextUtils.inline_code(text)
        text_color = TextUtils.text_color(text_color_center_c, color)
        text_color_center = TextUtils.center_text(text_color)
        text_color_center_cb = TextUtils.bold(text_color_center)
        text_color_center_cbi = TextUtils.italics(text_color_center_cb)

        expects = text_color_center_cbi
        actual = TextUtils.text_format(
            text, bold_italics_code="bci", color="red", align="center"
        )

        self.assertEqual(expects, actual)

    def test_add_tooltip(self):
        expects = "https://link.com 'tooltip'"

        self.assertEqual(
            expects, TextUtils.add_tooltip(link="https://link.com", tip="tooltip")
        )

    def test_align_block(self):
        for align in ("left", "center", "right"):
            with self.subTest(align=align):
                expects = f'<div align="{align}">\n\nSome text\n\n</div>'
                self.assertEqual(expects, TextUtils.align_block("Some text", align))

    def test_align_block_without_align(self):
        self.assertEqual("Some text", TextUtils.align_block("Some text", ""))

    def test_align_block_invalid_align(self):
        with self.assertRaises(ValueError):
            TextUtils.align_block("Some text", "middle")

    def test_text_format_invalid_align(self):
        with self.assertRaises(ValueError):
            TextUtils.text_format("Some text", align="Center")

    def test_text_format_left_right_align_unchanged(self):
        for align in ("left", "right"):
            with self.subTest(align=align):
                self.assertEqual("Some text", TextUtils.text_format("Some text", align=align))

    def test_align_block_with_enum(self):
        for align in Align:
            with self.subTest(align=align):
                expects = f'<div align="{align.value}">\n\nSome text\n\n</div>'
                self.assertEqual(expects, TextUtils.align_block("Some text", align))

    def test_text_format_center_with_enum(self):
        self.assertEqual(
            TextUtils.text_format("Some text", align="center"),
            TextUtils.text_format("Some text", align=Align.CENTER),
        )

    def test_align_from_value(self):
        self.assertIs(Align.from_value("right"), Align.RIGHT)
        self.assertIs(Align.from_value(Align.LEFT), Align.LEFT)
        self.assertIsNone(Align.from_value(""))
        self.assertEqual(Align.CENTER, "center")
