# Python
#
# This module implements a text class that allows to modify and create text on Markdown files.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll
from typing import Optional

from mdutils._shared.references import Reference
from mdutils.tools.TextUtils import TextUtils


__all__ = ["Inline", "Reference"]


class Inline:
    @staticmethod
    def new_link(link: str, text: Optional[str] = None, tooltip: Optional[str] = None):
        """
        :param link:
        :type link: str
        :param text: Text that is going to be displayed in the markdown file as a link.
        :type text: str
        :param tooltip: Add a tool tip on the image.
        :type tooltip: str
        :return: ``'[' + text +'](' + link + 'tooltip' + ')'`` or if link is only defined: ```<` + link '>'``.
        :rtype: str
        """

        if tooltip:
            if text is None:
                return Inline.__md_link(
                    link=TextUtils.add_tooltip(link=link, tip=tooltip), text=link
                )

            return Inline.__md_link(
                link=TextUtils.add_tooltip(link=link, tip=tooltip), text=text
            )

        if text is None:
            return "<" + link + ">"

        return Inline.__md_link(link=link, text=text)

    @staticmethod
    def __md_link(link: str, text: str):
        return TextUtils.text_external_link(text, link)


if __name__ == "__main__":
    import doctest

    doctest.testmod()
