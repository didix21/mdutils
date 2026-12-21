# Python
#
# This module implements a text class that allows to modify and create text on Markdown files.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll


class Html:
    @staticmethod
    def paragraph(text: str, align: str | None = None) -> str:
        """
        :param text:
        :param align: ``center`` or ``right``.
        :type align: str
        :return: ``"<p align=\"{}\">\\n    {}\\n</p>".format(align, text)``.
        :rtype: str
        """

        if align is None:
            return f"<p>\n    {text}\n</p>"

        if align is not None and align not in ["left", "center", "right"]:
            raise KeyError

        return f'<p align="{align}">\n    {text}\n</p>'

    @classmethod
    def image(cls, path: str, size: str | None = None, align: str | None = None) -> str:
        """

        :param path:
        :type path: str
        :param size: (In px) for width write ``'<int>'``, for height write ``'x<int>'`` or \
        width and height ``'<int>x<int>``.
        :type size: str
        :param align: can be ``'left'``, ``'center'`` or ``'right'``.
        :type align: str
        :return: html format
        :rtype: str

        :Example:

        >>> Html.image(path='../image.jpg', size='200', align='center')
        '<p align="center">\\n    <img src="../image.jpg" width="200"/>\\n</p>'
        >>> Html.image(path='../image.jpg', size='x200', align='left')
        '<p align="left">\\n    <img src="../image.jpg" height="200"/>\\n</p>'
        >>> Html.image(path='../image.jpg', size='300x400')
        '<img src="../image.jpg" width="300" height="400"/>'
        """

        if align:
            return cls.paragraph(text=cls.__html_image(path=path, size=size), align=align)

        return cls.__html_image(path=path, size=size)

    @classmethod
    def __html_image(cls, path: str, size: str | None = None):
        if size:
            return f'<img src="{path}" {HtmlSize.size_to_width_and_height(size=size)}/>'
        return f'<img src="{path}" />'


class HtmlSize:
    @classmethod
    def size_to_width_and_height(cls, size: str) -> str:
        size = cls.__pre_process_size(size=size)
        if size.isdigit():
            return cls.__get_width(size=size)

        if size.startswith("x"):
            height = size[1:]
            if height.isdigit():
                return cls.__get_height(size=height)

            raise SizeBadFormat(size)

        width_height = size.split("x")

        if len(width_height) == 2 and width_height[0].isdigit() and width_height[1].isdigit():
            return f"{cls.__get_width(width_height[0])} {cls.__get_height(width_height[1])}"

        raise SizeBadFormat(size)

    @classmethod
    def __pre_process_size(cls, size: str) -> str:
        no_spaces = size.replace(" ", "")
        return no_spaces.lower()

    @classmethod
    def __get_width(cls, size: str) -> str:
        return f'width="{int(size)}"'

    @classmethod
    def __get_height(cls, size: str):
        return f'height="{int(size)}"'


class SizeBadFormat(Exception):
    """Raise exception when size does not match the expected format"""

    def __init__(self, message):
        Exception.__init__(
            self,
            f"Unexpected format: {message}. Expected: '<int>', 'x<int>' or '<int>x<int>'",
        )

    pass
