# Python
#
# This module implements the Main Markdown class.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2018 Dídac Coll

"""Module **mdutils**

The available features are:
    * Create Headers, Til 6 sub-levels.
    * Auto generate a table of contents.
    * Create List and sub-list.
    * Create paragraph.
    * Generate tables of different sizes.
    * Insert Links.
    * Insert Code.
    * Place text anywhere using a marker.
"""

import warnings
from textwrap import fill

from mdutils._shared.anchors import slugify
from mdutils.elements._bridge import render_element
from mdutils.elements.core import Block
from mdutils.fileutils.fileutils import MarkDownFile
from mdutils.tools.Header import Header, HeaderStyle
from mdutils.tools.Image import Image
from mdutils.tools.Link import Inline, Reference
from mdutils.tools.MDList import MDCheckbox, MDList
from mdutils.tools.Table import Table
from mdutils.tools.TableOfContents import TableOfContents
from mdutils.tools.TextUtils import Align, TextUtils

_STYLES = "Format the text with Bold, Italic or Code from mdutils.elements, as in str(Bold(text))."
_COLOR = "It has no replacement, because GitHub and other renderers remove the color."
_MARKERS = "Use mdutils.elements, where each element shows up where you create it."


def _deprecated(name: str, advice: str) -> None:
    """Warn that ``name`` will be removed. Call it directly from the public method, so it shows the user's line."""
    warnings.warn(
        f"{name} is deprecated and will be removed in mdutils 3.0.0. {advice}",
        DeprecationWarning,
        stacklevel=3,
    )


class MdUtils:
    """This class give some basic methods that helps the creation of Markdown files while you are executing a python
    code.

    The ``__init__`` variables are:

    - **file_name:** it is the name of the Markdown file.
    - **author:** it is the author fo the Markdown file.
    - **header:** it is an instance of Header Class.
    - **textUtils:** it is an instance of TextUtils Class.
    - **title:** it is the title of the Markdown file. It is written with Setext-style unless otherwise specified.
    - **table_of_contents:** it is the table of contents, it can be optionally created.
    - **file_data_text:** contains all the file data that will be written on the markdown file.
    """

    def __init__(self, file_name: str, title: str = "", author: str = "", title_header_style: str = "setext"):
        """

        :param file_name: it is the name of the Markdown file.
        :type file_name: str
        :param title: it is the title of the Markdown file. It is written with Setext-style.
        :type title: str
        :param author: it is the author fo the Markdown file.
        :type author: str
        """
        self.file_name = file_name
        self.author = author
        self.textUtils = TextUtils
        self.title = str(Header(level=1, title=title, style=HeaderStyle[title_header_style.upper()]))
        self._title_text = title
        self.table_of_contents = ""
        self.file_data_text = ""
        # Every header added with ``new_header``, in document order, as ``(level, title, listed)``. Headers that are
        # not listed in the table of contents still take an anchor, so they are needed to number duplicates.
        self._headers: list[tuple[int, str, bool]] = []
        # For each marker made by ``create_marker``, how many headers had been added before it.
        self._headers_before_marker: dict[str, int] = {}
        # The anchors that ``add`` has to avoid, and how many of ``_headers`` are already in them.
        self._anchors: dict[str, int] = {}
        self._anchored_headers = 0
        self.reference = Reference()
        self.image = Image(reference=self.reference)

    def create_md_file(self) -> MarkDownFile:
        """It creates a new Markdown file.
        :return: return an instance of a MarkDownFile."""
        md_file = MarkDownFile(self.file_name)
        md_file.rewrite_all_file(data=self.get_md_text())
        return md_file

    def get_md_text(self) -> str:
        """Instead of writing the markdown text into a file it returns it as a string.

        The title, table of contents, body and references are separated by a single blank line. The text never
        starts with blank lines and ends with exactly one newline, or is empty if nothing was added.

        A ``UserWarning`` is emitted for each marker created with ``create_marker`` that was never replaced, because
        the raw marker ends up in the text.

        :return: return a string with the markdown text."""
        sections = (
            self.title,
            self.table_of_contents,
            self.file_data_text,
            self.reference.get_references_as_markdown(),
        )
        text = "\n\n".join(section.strip("\n") for section in sections if section.strip("\n"))
        self._warn_unreplaced_markers(text)
        return text + "\n" if text else ""

    def _warn_unreplaced_markers(self, text: str) -> None:
        for marker in self._headers_before_marker:
            if marker not in text:
                continue
            name = marker[len("##--[") : -len("]--##")]
            warnings.warn(
                f"Marker '{name}' was never replaced, so '{marker}' is written to the markdown text. "
                "Pass the marker to a method that takes marker=, such as write() or new_table_of_contents().",
                UserWarning,
                stacklevel=3,
            )

    def add(self, element: Block, level: int | None = None) -> str:
        """Add an element of :mod:`mdutils.elements`, to use the new elements in a document made with this class.

        The element goes at the end of the text, with a blank line before it. The table of contents includes its
        sections.

        :param element: any block, such as a ``Table``, or a ``Section`` with everything in it. Create it outside the
            ``with`` of a ``Document``.
        :type element: Block
        :param level: heading level of the section, from 1 to 6. The sections inside it are one level deeper. By
            default it is 2 when the document has a title and 1 when it doesn't, as in ``Document``.
        :type level: int
        :return: the element in markdown format.
        :rtype: str

        .. note::
            A ``TableOfContents`` added this way only has the sections of the element it is in. For the whole document,
            use :meth:`new_table_of_contents`.

        :Example:

        >>> from mdutils import MdUtils
        >>> from mdutils.elements import Alert, Paragraph, Section, Table
        >>> md = MdUtils("report", title="Report")
        >>> header = md.new_header(2, "Summary")
        >>> table = md.add(Table(["Suite", "Status"], [["unit", "pass"]]))
        >>> with Section("Failures") as failures:
        ...     with Alert("tip"):
        ...         text = Paragraph("None.")
        >>> print(md.add(failures))
        ## Failures
        <BLANKLINE>
        > [!TIP]
        > None.
        """
        if level is None:
            level = 2 if self._title_text else 1
        elif level not in range(1, 7):
            raise ValueError(f"The level must be between 1 and 6, not {level}")
        try:
            text, headers = render_element(element, level, self.__used_anchors())
        except Exception:
            # The element could have added some of its anchors before the error.
            self._anchors, self._anchored_headers = {}, 0
            raise
        self._headers.extend(headers)
        self._anchored_headers = len(self._headers)
        if text:
            # The last line break keeps the next ``new_line`` or ``new_list`` out of the element.
            self.___update_file_data(f"\n\n{text}\n")
        return text

    def __used_anchors(self) -> dict[str, int]:
        """Return the anchors of the title and of every header so far. Only the new headers are read each time."""
        if not self._anchors and self._title_text:
            slugify(self._title_text, self._anchors)
        for _, title, _ in self._headers[self._anchored_headers :]:
            slugify(title, self._anchors)
        self._anchored_headers = len(self._headers)
        return self._anchors

    def read_md_file(self, file_name: str) -> str:
        """Reads a Markdown file and save it to global class `file_data_text`.

        :param file_name: Markdown file's name that has to be read.
        :type file_name: str
        :return: optionally returns the file data content.
        :rtype: str
        """
        file_data = MarkDownFile().read_file(file_name)
        self.___update_file_data(file_data)

        return file_data

    def new_header(
        self,
        level: int,
        title: str,
        style: str = "atx",
        add_table_of_contents: bool | str = True,
        header_id: str = "",
    ) -> str:
        """Add a new header to the Markdown file.

        :param level: Header level. *atx* style can take values 1 til 6 and *setext* style take values 1 and 2.
        :type level: int
        :param title: Header title.
        :type title: str
        :param style: Header style, can be ``'atx'`` or ``'setext'``. By default ``'atx'`` style is chosen.
        :type style: str
        :param add_table_of_contents: whether the table of contents includes the header. ``'y'`` and ``'n'`` still work,
            but they are deprecated.
        :type add_table_of_contents: bool
        :param header_id: ID of the header for extended Markdown syntax
        :type header_id: str
        :return: the header in markdown format. Not necessary to take it, if only has to be written to the file.
        :rtype: str

        :Example:

        >>> from mdutils import MdUtils
        >>> mdfile = MdUtils("Header_Example")
        >>> mdfile.new_header(level=2, title='Header Level 2 Title', style='atx')
        '\\n## Header Level 2 Title\\n'
        >>> mdfile.new_header(level=2, title='Header Title', style='setext')
        '\\nHeader Title\\n------------\\n'

        """
        # Build (and so validate) the header before recording it: a failed call
        # must not leave a phantom header behind to consume a TOC anchor.
        header = str(Header(level, title, HeaderStyle[style.upper()], header_id))
        if isinstance(add_table_of_contents, str):
            _deprecated(f"add_table_of_contents={add_table_of_contents!r}", "Use True or False.")
            add_table_of_contents = add_table_of_contents == "y"
        self._headers.append((level, title, add_table_of_contents))
        self.___update_file_data(header)
        return header

    def new_table_of_contents(self, table_title: str = "Table of contents", depth: int = 1, marker: str = "") -> str:
        """Table of contents can be created if Headers of 'atx' style have been defined.

        This method allows to create a table of contents and define a title for it. Moreover, `depth` allows user to
        define how many levels of headers will be placed in the table of contents.
        If no marker is defined, the table of contents will be placed automatically after the file's title.

        :param table_title: The table content's title, by default "Table of contents"
        :type table_title: str
        :param depth: allows to include atx headers 1 through 6. Possible values: 1, 2, 3, 4, 5, or 6.
        :type depth: int
        :param marker: deprecated, allows to place the table of contents using a marker.
        :type marker: str
        :return: a string with the data is returned.
        :rtype: str

        """

        if marker:
            _deprecated("marker", _MARKERS)
            self.table_of_contents = ""
            marker_table_of_contents = str(Header(level=1, title=table_title, style=HeaderStyle.SETEXT))
            marker_table_of_contents += TableOfContents().create_table_of_contents(
                self.__document_headers(table_title, marker), depth
            )
            self.file_data_text = self.__replace_marker(marker_table_of_contents, marker)
        else:
            marker_table_of_contents = ""
            self.table_of_contents += str(Header(level=1, title=table_title, style=HeaderStyle.SETEXT))
            self.table_of_contents += TableOfContents().create_table_of_contents(
                self.__document_headers(table_title, marker), depth
            )

        return self.table_of_contents + marker_table_of_contents

    def __document_headers(self, table_title: str, marker: str) -> list[tuple[int, str, bool]]:
        """Return every header of the document in order, as ``(level, title, listed)``, for the table of contents.

        Besides the headers added with ``new_header``, the document title and the table of contents' own header
        take an anchor, so they are included as not listed. Without a marker the table of contents goes after the
        title, before the body. With a marker made by ``create_marker`` it goes where the marker is. A marker that
        was not made by ``create_marker`` is treated as being at the start of the body.
        """
        headers = list(self._headers)
        headers.insert(self._headers_before_marker.get(marker, 0) if marker else 0, (1, table_title, False))
        if self._title_text:
            headers.insert(0, (1, self._title_text, False))
        return headers

    def new_table(
        self,
        columns: int,
        rows: int,
        text: list[str],
        text_align: str | list | None = "center",
        marker: str = "",
    ) -> str:
        """This method takes a list of strings and creates a table.

            Using arguments ``columns`` and ``rows`` allows to create a table of *n* columns and *m* rows. The
            ``columns * rows`` operations has to correspond to the number of elements of ``text`` list argument.
            Moreover, ``argument`` allows to place the table wherever you want from the file.

        :param columns: this variable defines how many columns will have the table.
        :type columns: int
        :param rows: this variable defines how many rows will have the table.
        :type rows: int
        :param text: it is a list containing all the strings which will be placed in the table.
        :type text: list
        :param text_align: allows to align all the cells to the ``'right'``, ``'left'`` or ``'center'``.
                            By default: ``'center'``.
        :type text_align: str
        :param marker: deprecated, using ``create_marker`` method can place the table anywhere of the markdown file.
        :type marker: str
        :return: can return the table created as a string.
        :rtype: str

        :Example:

        >>> from mdutils import MdUtils
        >>> md = MdUtils(file_name='Example')
        >>> text_list = ['List of Items', 'Description', 'Result',
        ...              'Item 1', 'Description of item 1', '10',
        ...              'Item 2', 'Description of item 2', '0']
        >>> table = md.new_table(columns=3, rows=3, text=text_list, text_align='center')
        >>> print(table)
        <BLANKLINE>
        |List of Items|Description|Result|
        | :---: | :---: | :---: |
        |Item 1|Description of item 1|10|
        |Item 2|Description of item 2|0|
        <BLANKLINE>


            .. csv-table:: **Table result on Markdown**
               :header: "List of Items", "Description", "Results"

               "Item 1", "Description of Item 1", 10
               "Item 2", "Description of Item 2", 0

        """

        new_table = Table()
        text_table = new_table.create_table(columns, rows, text, text_align)
        if marker:
            _deprecated("marker", _MARKERS)
            self.file_data_text = self.__replace_marker(text_table, marker)
        else:
            self.___update_file_data(text_table)

        return text_table

    def new_table_array(self, data: list[list[str]], text_align: str | list | None = None, marker: str = ""):
        """
        Create a table from a list of lists.
        """
        new_table = Table()
        text_table = new_table.create_table_array(data, text_align)
        if marker:
            _deprecated("marker", _MARKERS)
            self.file_data_text = self.__replace_marker(text_table, marker)
        else:
            self.___update_file_data(text_table)

        return text_table

    def new_paragraph(
        self,
        text: str = "",
        bold_italics_code: str = "",
        color: str = "black",
        align: str | Align = "",
        wrap_width: int = 0,
    ) -> str:
        """Add a new paragraph to Markdown file. The text is saved to the global variable file_data_text.

        :param text: is a string containing the paragraph text. Optionally, the paragraph text is returned.
        :type text: str
        :param bold_italics_code: deprecated, ``'b'``: **bold**, ``'i'``: *italics* and ``'c'``: ``inline_code``.
        :type bold_italics_code: str
        :param color: deprecated, it can change text color. For example: ``'red'``, ``'green'``, ``'orange'``...
        :type color: str
        :param align: ``Align.LEFT``, ``Align.CENTER`` or ``Align.RIGHT`` (or ``'left'``, ``'center'``, ``'right'``).
                      Wraps the paragraph in ``<div align="...">`` so block content such as tables is still rendered.
                      It aligns the content in HTML renderers only; where a table sits in a PDF is up to the converter
                      (pandoc centers tables). Use :meth:`new_table`'s ``text_align`` to align table columns.
        :type align: Union[str, Align]
        :param wrap_width: wraps text with designated width by number of characters. By default, long words are not
                           broken. Use width of 0 to disable wrapping.
        :type wrap_width: int
        :return:  ``'\\n\\n' + text``. Not necessary to take it, if only has to be written to
                    the file.
        :rtype: str

        """

        if bold_italics_code:
            _deprecated("bold_italics_code", _STYLES)
        if color != "black":
            _deprecated("color", _COLOR)
        if wrap_width > 0:
            text = fill(
                text,
                wrap_width,
                break_long_words=False,
                replace_whitespace=False,
                drop_whitespace=False,
            )

        if bold_italics_code or color != "black":
            text = self.textUtils.text_format(text, bold_italics_code, color)
        text = self.textUtils.align_block(text, align)

        self.___update_file_data("\n\n" + text)

        return self.file_data_text

    def new_line(
        self,
        text: str = "",
        bold_italics_code: str = "",
        color: str = "black",
        align: str | Align = "",
        wrap_width: int = 0,
    ) -> str:
        """Add a new line to Markdown file. The text is saved to the global variable file_data_text.

        :param text: is a string containing the paragraph text. Optionally, the paragraph text is returned.
        :type text: str
        :param bold_italics_code: deprecated, ``'b'``: **bold**, ``'i'``: *italics* and ``'c'``: ``inline_code``.
        :type bold_italics_code: str
        :param color: deprecated, it can change text color. For example: ``'red'``, ``'green'``, ``'orange'``...
        :type color: str
        :param align: Using this parameter you can align text. For example ``'right'``, ``'left'`` or ``'center'``.
        :type align: Union[str, Align]
        :param wrap_width: wraps text with designated width by number of characters. By default, long words are not
                           broken. Use width of 0 to disable wrapping.
        :type wrap_width: int
        :return: return a string ``'\\n' + text``. Not necessary to take it, if only has to be written to the
                    file.
        :rtype: str
        """

        if bold_italics_code:
            _deprecated("bold_italics_code", _STYLES)
        if color != "black":
            _deprecated("color", _COLOR)
        if wrap_width > 0:
            text = fill(
                text,
                wrap_width,
                break_long_words=False,
                replace_whitespace=False,
                drop_whitespace=False,
            )

        if bold_italics_code or color != "black" or align:
            self.___update_file_data("\n" + self.textUtils.text_format(text, bold_italics_code, color, align))
        else:
            self.___update_file_data("\n" + text)

        return self.file_data_text

    def write(
        self,
        text: str = "",
        bold_italics_code: str = "",
        color: str = "black",
        align: str | Align = "",
        marker: str = "",
        wrap_width: int = 0,
    ) -> str:
        """Write text in ``file_Data_text`` string.

        :param text: a text a string.
        :type text: str
        :param bold_italics_code: deprecated, ``'b'``: **bold**, ``'i'``: *italics* and ``'c'``: ``inline_code``.
        :type bold_italics_code: str
        :param color: deprecated, it can change text color. For example: ``'red'``, ``'green'``, ``'orange'``...
        :type color: str
        :param align: Using this parameter you can align text. For example ``'right'``, ``'left'`` or ``'center'``.
        :type align: Union[str, Align]
        :param wrap_width: wraps text with designated width by number of characters. By default, long words are not
                           broken. Use width of 0 to disable wrapping.
        :type wrap_width: int
        :param marker: deprecated, allows to replace a marker on some point of the file by the text.
        :type marker: str
        """

        if bold_italics_code:
            _deprecated("bold_italics_code", _STYLES)
        if color != "black":
            _deprecated("color", _COLOR)
        if wrap_width > 0:
            text = fill(
                text,
                wrap_width,
                break_long_words=False,
                replace_whitespace=False,
                drop_whitespace=False,
            )

        if bold_italics_code or color or align:
            new_text = self.textUtils.text_format(text, bold_italics_code, color, align)
        else:
            new_text = text

        if marker:
            _deprecated("marker", _MARKERS)
            self.file_data_text = self.__replace_marker(new_text, marker)
        else:
            self.___update_file_data(new_text)

        return new_text

    def insert_code(self, code: str, language: str = "") -> str:
        """This method allows to insert a peace of code on a markdown file.

        :param code: code string.
        :type code: str
        :param language: code language: python, c++, c#...
        :type language: str
        :return:
        :rtype: str
        """
        md_code = "\n\n" + self.textUtils.insert_code(code, language)
        self.___update_file_data(md_code)
        return md_code

    def create_marker(self, text_marker: str) -> str:
        """Deprecated. This will add a marker to ``file_data_text`` and returns the marker result in order to be used
            whenever you need.

            Markers allows to place them to the string data text and they can be replaced by a peace of text using
            ``place_text_using_marker`` method.

        :param text_marker: marker name.
        :type text_marker: str
        :return: return a marker of the following form: ``'##--[' + text_marker + ']--##'``
        :rtype: str
        """

        _deprecated("create_marker()", _MARKERS)
        new_marker = "##--[" + text_marker + "]--##"
        self._headers_before_marker[new_marker] = len(self._headers)
        self.___update_file_data(new_marker)
        return new_marker

    def place_text_using_marker(self, text: str, marker: str) -> str:
        """Deprecated. It replace a previous marker created with ``create_marker`` with a text string.

            This method is going to search for the ``marker`` argument, which has been created previously using
            ``create_marker`` method, in ``file_data_text`` string.

        :param text: the new string that will replace the marker.
        :type text: str
        :param marker: the marker that has to be replaced.
        :type marker: str
        :return: return a new file_data_text with the replace marker.
        :rtype: str
        """
        _deprecated("place_text_using_marker()", _MARKERS)
        return self.__replace_marker(text, marker)

    def __replace_marker(self, text: str, marker: str) -> str:
        return self.file_data_text.replace(marker, text)

    def ___update_file_data(self, file_data):
        self.file_data_text += file_data

    @staticmethod
    def new_inline_link(
        link: str,
        text: str | None = None,
        bold_italics_code: str = "",
        align: str | Align = "",
    ) -> str:
        """Creates a inline link in markdown format.

        :param link:
        :type link: str
        :param text: Text that is going to be displayed in the markdown file as a link.
        :type text: str
        :param bold_italics_code: deprecated, ``'b'``: **bold**, ``'i'``: *italics* and ``'c'``: ``inline_code``.
        :type bold_italics_code: str
        :param align: Using this parameter you can align text. For example ``'right'``, ``'left'`` or ``'center'``.
        :type align: Union[str, Align]
        :return: returns the link in markdown format ``'[ + text + '](' + link + ')'``. If text is not defined returns \
        ``'<' + link + '>'``.
        :rtype: str

        .. note::
            If param text is not provided, link param will be used instead.

        """
        n_text = link if text is None else text

        if bold_italics_code:
            _deprecated("bold_italics_code", _STYLES)
        if bold_italics_code or align:
            n_text = TextUtils.text_format(text=n_text, bold_italics_code=bold_italics_code, align=align)

        return Inline.new_link(link=link, text=n_text)

    def new_reference_link(
        self,
        link: str,
        text: str,
        reference_tag: str | None = None,
        bold_italics_code: str = "",
        align: str | Align = "",
    ) -> str:
        """Creates a reference link in markdown format. All references will be stored at the end of the markdown file.


        :param link:
        :type link: str
        :param text: Text that is going to be displayed in the markdown file as a link.
        :type text: str
        :param reference_tag: Tag that will be placed at the end of the markdown file jointly with the link.
        :type reference_tag: str
        :param bold_italics_code: deprecated, ``'b'``: **bold**, ``'i'``: *italics* and ``'c'``: ``inline_code``.
        :type bold_italics_code: str
        :param align: Using this parameter you can align text. For example ``'right'``, ``'left'`` or ``'center'``.
        :type align: Union[str, Align]
        :return: returns the link in markdown format ``'[ + text + '][' + link + ]'``.
        :rtype: str

        .. note::
            If param reference_tag is not provided, text param will be used instead.

        :Example:

        >>> from mdutils import MdUtils
        >>> from mdutils.elements import Bold
        >>> md = MdUtils("Reference link")
        >>> link = md.new_reference_link(link='https://github.com', text='github', reference_tag='git')
        >>> print(repr(link))
        '[github][git]'
        >>> link = md.new_reference_link(link='https://github.com/didix21/mdutils', text='mdutils')
        >>> print(repr(link))
        '[mdutils]'
        >>> link = md.new_line(md.new_reference_link(link='https://github.com/didix21/mdutils',
        ...                                          text=str(Bold('mdutils')), reference_tag='md'))
        >>> print(repr(link))
        '\\n[**mdutils**][md]'

        """

        if reference_tag is None:
            if bold_italics_code != "":
                raise TypeError("For using bold_italics_code param, reference_tag must be defined")
            if align != "":
                raise TypeError("For using align, reference_tag must be defined")

        if bold_italics_code:
            _deprecated("bold_italics_code", _STYLES)
        n_text = text
        if bold_italics_code or align:
            n_text = self.textUtils.text_format(text=n_text, bold_italics_code=bold_italics_code, align=align)

        return self.reference.new_link(link=link, text=n_text, reference_tag=reference_tag)

    @staticmethod
    def new_inline_image(text: str, path: str) -> str:
        """Add inline images in a markdown file. For example ``[MyImage](../MyImage.jpg)``.

        :param text: Text that is going to be displayed in the markdown file as a iamge.
        :type text: str
        :param path: Image's path / link.
        :type path: str
        :return: return the image in markdown format ``'![ + text + '](' + path + ')'``.
        :rtype: str

        """

        return Image.new_inline_image(text=text, path=path)

    def new_reference_image(self, text: str, path: str, reference_tag: str | None = None) -> str:
        """Add reference images in a markdown file. For example ``[MyImage][my_image]``. All references will be stored
        at the end of the markdown file.

        :param text: Text that is going to be displayed in the markdown file as a image.
        :type text: str
        :param path: Image's path / link.
        :type path: str
        :param reference_tag: Tag that will be placed at the end of the markdown file jointly with the image's path.
        :type reference_tag: str
        :return: return the image in markdown format ``'![ + text + '][' + reference_tag + ']'``.
        :rtype: str

        .. note::
            If param reference_tag is not provided, text param will be used instead.
        """
        return self.image.new_reference_image(text=text, path=path, reference_tag=reference_tag)

    def new_list(self, items: list[str], marked_with: str = "-") -> str:
        """Add unordered or ordered list in MarkDown file.

        :param items: Array of items for generating the list.
        :type items: [str]
        :param marked_with: By default has the value of ``'-'``, can be ``'+'``, ``'*'``. If you want to generate
         an ordered list then set to ``'1'``.
        :type marked_with: str
        :return: the list in markdown format, ``'\\n' + list``. Not necessary to take it, if only has to be \
        written to the file.
        :rtype: str
        """
        md_list = "\n" + MDList(items, marked_with).get_md()
        self.___update_file_data(md_list)
        return md_list

    def new_checkbox_list(self, items: list[str], checked: bool = False) -> str:
        """Add checkbox list in MarkDown file.

        :param items: Array of items for generating the checkbox list.
        :type items: [str]
        :param checked: if you set this to ``True``. All checkbox will be checked. By default is ``False``.
        :type checked: bool
        :return: the checkbox list in markdown format, ``'\\n' + list``. Not necessary to take it, if only has \
        to be written to the file.
        :rtype: str
        """
        md_checkbox_list = "\n" + MDCheckbox(items=items, checked=checked).get_md()
        self.___update_file_data(md_checkbox_list)
        return md_checkbox_list


if __name__ == "__main__":
    import doctest

    doctest.testmod()
