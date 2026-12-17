# Python
#
# This module implements a text class that allows to modify and create text on Markdown files.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll
import re
from enum import Enum
from typing import Optional, Union


class Align(str, Enum):
    """Text alignment. Plain strings such as ``'center'`` are accepted wherever an ``Align`` is."""

    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"

    @classmethod
    def from_value(cls, align: Union[str, "Align", None]) -> Optional["Align"]:
        """Convert ``align`` to an ``Align``. Empty values return ``None``.

        :raises ValueError: if ``align`` is not ``'left'``, ``'center'`` or ``'right'``.
        """
        if not align:
            return None
        try:
            return cls(align)
        except ValueError:
            raise ValueError(
                f"unexpected align value '{align}', options available: 'left', 'center' or 'right'."
            ) from None


class TextUtils:
    """This class helps to create bold, italics and change color text."""

    @staticmethod
    def bold(text: str) -> str:
        """Bold text converter.

        :param text: a text string.
        :type text: str
        :return: a string like this example: ``'**text**'``
        :rtype: str"""
        return "**" + text + "**"

    @staticmethod
    def italics(text: str) -> str:
        """Italics text converter.

        :param text: a text string.
        :type text: str
        :return: a string like this example: ``'*text*'``
        :rtype: str

        :Example:

        >>> TextUtils.italics("text")
        '*text*'
        """
        return "*" + text + "*"

    @staticmethod
    def inline_code(text: str) -> str:
        """Inline code text converter.

        :param text: a text string.
        :type text: str
        :return: the text between double backticks. If the text contains backticks, the delimiter is
            at least one backtick longer than the longest run of backticks in it.
        :rtype: str

        :Example:

        >>> TextUtils.inline_code("text")
        '``text``'
        """
        # CommonMark closes a code span at the first backtick run as long as the opening one, so the
        # delimiter must be longer than any run in the text. A leading or trailing backtick needs a space.
        fence = "`" * max(2, TextUtils._longest_backtick_run(text) + 1)
        content = text
        if content.startswith("`") or content.endswith("`"):
            content = " " + content + " "
        return fence + content + fence

    @staticmethod
    def center_text(text: str) -> str:
        """Place a text string to center.

        :param text: a text string.
        :type text: str
        :return: a string like this exampple: ``'<center>text</center>'``
        """
        return "<center>" + text + "</center>"

    @staticmethod
    def align_block(text: str, align: Union[str, Align]) -> str:
        """Align a block of Markdown (paragraph, table, list...) with an HTML ``div``.

        The blank lines inside the ``div`` let Markdown renderers keep parsing the content as Markdown.
        Renderers that ignore raw HTML, such as pandoc's LaTeX/PDF output, ignore the alignment.

        :param text: a block of Markdown text.
        :type text: str
        :param align: ``Align.LEFT``, ``Align.CENTER`` or ``Align.RIGHT`` (or ``'left'``, ``'center'``, ``'right'``).
        :type align: Union[str, Align]
        :return: a string like this example: ``'<div align="center">\\n\\ntext\\n\\n</div>'``
        :rtype: str
        """
        resolved_align = Align.from_value(align)
        if resolved_align is None:
            return text
        return f'<div align="{resolved_align.value}">\n\n{text}\n\n</div>'

    @staticmethod
    def text_color(text: str, color: str = "black") -> str:
        """Change text color.

        :param text: it is the text that will be changed its color.
        :param color: it is the text color: ``'orange'``, ``'blue'``, ``'red'``...
                      or a **RGB** color such as ``'#ffce00'``.
        :return: a string like this one: ``'<font color='color'>'text'</font>'``
        :type text: str
        :type color: str
        :rtype: str
        """
        return '<font color="' + color + '">' + text + "</font>"

    @staticmethod
    def text_external_link(text: str, link: str = "") -> str:
        """Using this method can be created an external link of a file or a web page.

        :param text: Text to be displayed.
        :type text: str
        :param link: External Link.
        :type link: str
        :return: return a string like this: ``'[Text to be shown](https://write.link.com)'``
        :rtype: str"""

        return "[" + text + "](" + link + ")"

    @staticmethod
    def insert_code(code: str, language: str = "") -> str:
        """This method allows to insert a peace of code.

        :param code: code string.
        :type code: str
        :param language: code language: python. c++, c#...
        :type language: str
        :return: markdown style. If the code contains backticks, the fence is one backtick longer
            than the longest run of backticks in it.
        :rtype: str
        """
        # The closing fence must be at least as long as the opening one, so a fence longer than any
        # backtick run in the code keeps a "```" line inside the code from ending the block early.
        fence = "`" * max(3, TextUtils._longest_backtick_run(code) + 1)
        return fence + language + "\n" + code + "\n" + fence

    @staticmethod
    def text_format(
        text: str, bold_italics_code: str = "", color: str = "black", align: Union[str, Align] = ""
    ) -> str:
        """Text format helps to write multiple text format such as bold, italics and color.

        :param text: it is a string in which will be added the mew format
        :param bold_italics_code: using `'b'`: **bold**, `'i'`: _italics_ and `'c'`: `inline_code`.
        :param color: Can change text color. For example: 'red', 'green, 'orange'...
        :param align: ``Align.CENTER`` wraps the text in ``<center>`` tags. ``'left'`` and ``'right'`` are accepted but
                      have no inline effect; use :meth:`align_block` to align block content.
        :return: return a string with the new text format.
        :type text: str
        :type bold_italics_code: str
        :type color: str
        :type align: Union[str, Align]
        :rtype: str

        :Example:

        >>> from mdutils.tools.TextUtils import TextUtils
        >>> TextUtils.text_format(text='Some Text Here', bold_italics_code='bi', color='red', align='center')
        '***<center><font color="red">Some Text Here</font></center>***'
        """
        resolved_align = Align.from_value(align)
        new_text_format = text
        if bold_italics_code:
            if (
                ("c" in bold_italics_code)
                or ("b" in bold_italics_code)
                or ("i" in bold_italics_code)
            ):
                if "c" in bold_italics_code:
                    new_text_format = TextUtils.inline_code(new_text_format)
            else:
                raise ValueError(
                    "unexpected bold_italics_code value, options available: 'b', 'c' or 'i'."
                )

        if color != "black":
            new_text_format = TextUtils.text_color(new_text_format, color)

        if resolved_align is Align.CENTER:
            new_text_format = TextUtils.center_text(new_text_format)

        if bold_italics_code:
            if (
                ("c" in bold_italics_code)
                or ("b" in bold_italics_code)
                or ("i" in bold_italics_code)
            ):
                if "b" in bold_italics_code:
                    new_text_format = TextUtils.bold(new_text_format)
                if "i" in bold_italics_code:
                    new_text_format = TextUtils.italics(new_text_format)
            else:
                raise ValueError(
                    "unexpected bold_italics_code value, options available: 'b', 'c' or 'i'."
                )

        return new_text_format

    @staticmethod
    def add_tooltip(link: str, tip: str) -> str:
        """
        :param link:
        :type link: str
        :param tip:
        :type tip: str
        :return: ``link + "'" + format + "'"``
        """
        return link + " '{}'".format(tip)

    @staticmethod
    def _longest_backtick_run(text: str) -> int:
        """Length of the longest run of consecutive backticks in ``text`` (0 if none)."""
        return max((len(run) for run in re.findall(r"`+", text)), default=0)


if __name__ == "__main__":
    import doctest

    doctest.testmod()
