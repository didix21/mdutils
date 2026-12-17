# Python
#
# This module implements a text class that allows to modify and create text on Markdown files.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll
from typing import Dict, List, Optional, Tuple, Union, cast

from mdutils._shared.anchors import slugify


class TableOfContents:
    def _loop_through(
        self, elements, tab: str = "", depth: int = 1, occurrences: Optional[Dict[str, int]] = None
    ) -> str:
        """Method that go through a list of elements that contain strings and other list and return a string.

        The returned string is ready to be written in a markdown file in order to create a table of contents.

        :param elements: contain all the headers defined on the main class.
        :param tab: Inserts tabulations.
        :param depth: allows to include atx headers 1 through 6. Possible values: 1, 2, 3, 4, 5, or 6.
        :param occurrences: anchors already used in the document, so duplicate headers get unique anchors.
        :type elements: list
        :type tab: str
        :type depth: int
        :rtype: str
        """
        if occurrences is None:
            occurrences = {}
        elements_to_string = ""
        for item in elements:
            if isinstance(item, list):
                # Headers below ``depth`` are not listed, but they still take their anchors, like on GitHub.
                sub_items = self._loop_through(item, tab=tab + "\t", depth=depth - 1, occurrences=occurrences)
                if depth > 1:
                    elements_to_string += sub_items
            else:
                elements_to_string += self._toc_item(item, tab, occurrences)

        return elements_to_string

    @staticmethod
    def _toc_item(title: str, tab: str, occurrences: Optional[Dict[str, int]] = None) -> str:
        anchor = slugify(title, occurrences)
        return "\n" + tab + "* [" + title + "](#" + anchor + ")"

    def _render_headers(self, headers: List[Tuple[int, str]], depth: int) -> str:
        """Render a flat list of ``(level, title)`` headers as a nested table of contents.

        Each header is nested under the closest previous header with a lower level, so skipped levels
        (e.g. a level 2 header without a level 1 one) never create empty parents. ``depth`` is counted from the
        shallowest header in the list.

        :param headers: headers in document order, as ``(level, title)`` tuples.
        :param depth: how many header levels to include, starting from the shallowest one.
        :rtype: str
        """
        if not headers:
            return ""

        top_level = min(level for level, _ in headers)
        open_levels: List[int] = []
        occurrences: Dict[str, int] = {}
        elements_to_string = ""
        for level, title in headers:
            if level - top_level >= depth:
                # Not listed, but it still takes its anchor, like on GitHub.
                slugify(title, occurrences)
                continue
            while open_levels and open_levels[-1] >= level:
                open_levels.pop()
            elements_to_string += self._toc_item(title, "\t" * len(open_levels), occurrences)
            open_levels.append(level)

        return elements_to_string

    def create_table_of_contents(
        self,
        array_of_title_contents: Union[List[str], List[Tuple[int, str]]],
        depth: int = 1,
    ) -> str:
        """This method can create a table of contents using an array of the different titles. The depth can be changed.
        :param array_of_title_contents: either a nested list of header titles, where each title is followed by a list
            with its sub-headers, or a flat list of ``(level, title)`` tuples in document order. With tuples, levels may
            be skipped and ``depth`` is counted from the shallowest header.
        :type array_of_title_contents: list
        :param depth: allows to include atx headers 1 through 6. Possible values: 1, 2, 3, 4, 5, or 6.
        :type depth: int
        :return: return a string ready to be written to a Markdown file.
        :rtype: str
        """
        if depth in range(1, 7):
            table_of_contents = ""
            if array_of_title_contents and all(
                isinstance(item, tuple) for item in array_of_title_contents
            ):
                table_of_contents += self._render_headers(
                    cast(List[Tuple[int, str]], array_of_title_contents), depth
                )
            else:
                table_of_contents += self._loop_through(
                    array_of_title_contents, depth=depth
                )
            table_of_contents += "\n"
            return table_of_contents
        else:
            raise ValueError(
                "depth's expected value: between 1 and 6, but depth = " + str(depth)
            )


if __name__ == "__main__":
    import doctest

    doctest.testmod()
