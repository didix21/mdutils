# Python
#
# This module implements the reference store shared by the Markdown builders.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll
import warnings
from typing import Optional


class Reference:
    def __init__(self):
        self.references = {}
        self._links = {}

    def get_references(self) -> dict:
        """
        :return:
        :rtype: dict
        """
        return self.references

    def get_references_as_markdown(self) -> str:
        """
        :return:
        :rtype: str
        """
        if not bool(self.references):
            return ""

        references_as_markdown = ""
        for key in sorted(self.references.keys()):
            references_as_markdown += "[" + key + "]: " + self.references[key] + "\n"
        return "\n\n\n" + references_as_markdown

    def new_link(
        self, link: str, text: str, reference_tag: Optional[str] = None, tooltip: Optional[str] = None
    ) -> str:
        """
        :param link:
        :type link: str
        :param text: Text that is going to be displayed in the markdown file as a link.
        :type text: str
        :param reference_tag: Reference that will be saved on reference dict.
        :type reference_tag: str
        :param tooltip: Add a tooltip on the link.
        :type tooltip: str
        :return: ``'[' + text + '][' + reference_tag + ']'`` or if reference_Tag is not defined: ``'[' + text + ']'``.
        :rtype: str
        """
        if reference_tag is None:
            self.__update_ref(link, text, tooltip)
            return "[" + text + "]"

        self.__update_ref(link, reference_tag, tooltip)
        return "[" + text + "][" + reference_tag + "]"

    def __update_ref(self, link: str, reference_tag: str, tooltip: Optional[str] = None):
        if reference_tag in self.references:
            previous_link = self._links.get(reference_tag, self.references[reference_tag])
            if previous_link != link:
                warnings.warn(
                    "Reference tag '"
                    + reference_tag
                    + "' is already defined for '"
                    + previous_link
                    + "'; ignoring the new link '"
                    + link
                    + "'.",
                    UserWarning,
                    stacklevel=3,
                )
            return

        self._links[reference_tag] = link
        if tooltip is not None:
            self.references.update(
                {reference_tag: link + " '{}'".format(tooltip)}
            )
            return

        self.references.update({reference_tag: link})
