Migrating from MdUtils
======================

You don't have to migrate: ``MdUtils`` still works in 2.x, and it writes the same Markdown as before. Some of its
parameters are deprecated and will be removed in 3.0. This page shows how to replace them, and how to move to
``mdutils.elements`` little by little or all at once.

What is deprecated
------------------

These emit a ``DeprecationWarning``. Python shows it by default only for the script you run, so use
``python -W default`` to see all of them.

.. list-table::
   :header-rows: 1

   * - Deprecated in ``MdUtils``
     - Use instead
   * - ``bold_italics_code="b"``, ``"i"``, ``"c"``
     - ``Bold``, ``Italic`` and ``Code``, as in ``str(Bold("text"))``
   * - ``color="red"``
     - Nothing. It writes ``<font>`` tags, which GitHub and other renderers remove
   * - ``add_table_of_contents="y"``, ``"n"``
     - ``True`` and ``False``
   * - ``create_marker()``, ``place_text_using_marker()``, ``marker=``
     - ``mdutils.elements``, where each element goes where you create it
   * - ``Header.choose_header()``
     - ``str(Header(...))``

Step by step
------------

``MdUtils.add()`` puts an element in a document made with ``MdUtils``, so you can replace one call at a time. The table
of contents includes the sections you add.

.. code-block:: python

    from mdutils import MdUtils
    from mdutils.elements import Paragraph, Section, Table

    md = MdUtils(file_name="report", title="Report")
    md.new_header(level=2, title="Summary")
    md.add(Table(["Suite", "Failed"], [["unit", 0]]))

    with Section("Failures") as failures:
        Paragraph("None.")
    md.add(failures)

    md.new_table_of_contents(depth=2)
    print(md.get_md_text())

.. code-block:: markdown

    Report
    ======

    Table of contents
    =================

    * [Summary](#summary)
    * [Failures](#failures)

    ## Summary


    | Suite | Failed |
    | --- | --- |
    | unit | 0 |


    ## Failures

    None.

Sections start at ``##`` when the document has a title and at ``#`` when it doesn't. To choose another level, use
``md.add(failures, level=3)``.

Create the elements outside the ``with`` of a ``Document``. A ``TableOfContents`` that you add has only the sections of
the element it is in, so keep ``new_table_of_contents`` until you move the whole document.

What replaces each method
-------------------------

.. list-table::
   :header-rows: 1

   * - ``MdUtils``
     - ``mdutils.elements``
   * - ``MdUtils(file_name, title)``
     - ``Document(title)``
   * - ``create_md_file()``
     - ``doc.write("report.md")``, with the extension
   * - ``get_md_text()``
     - ``str(doc)``
   * - ``new_header(level, title)``
     - ``with Section(title):``, without a level
   * - ``new_header(..., header_id=...)``
     - No equivalent. GitHub doesn't support it
   * - ``new_table_of_contents(depth=...)``
     - ``TableOfContents(depth)``, where you want it, in a ``Section`` if it needs a title
   * - ``new_paragraph(text)``, ``new_line(text)``, ``write(text)``
     - ``Paragraph(text)``. To break a line inside a paragraph, end it with a backslash
   * - ``wrap_width=...``
     - ``Paragraph(textwrap.fill(text, width))``
   * - ``align="center"``
     - ``with Aligned("center"):``
   * - ``new_table(columns, rows, text)``, ``new_table_array(data)``
     - ``Table(header, rows)``
   * - ``new_list(items)``
     - ``BulletList(items)``
   * - ``new_list(items, marked_with="1")``
     - ``NumberedList(items)``
   * - ``new_checkbox_list(items)``
     - ``TaskList(items)``
   * - ``insert_code(code, language)``
     - ``CodeBlock(code, language)``
   * - ``new_inline_link(link, text)``
     - ``Link(text, url)``. The text goes first
   * - ``new_reference_link(...)``, ``new_reference_image(...)``
     - ``Link`` and ``Image``. Readers see the same
   * - ``new_inline_image(text, path)``
     - ``Image(alt, src)``, in a ``Paragraph``
   * - ``Html.image(path, size, align)``
     - ``Paragraph(Image(alt, src, width=..., height=...))``, in ``with Aligned(align):`` to align it
   * - ``read_md_file(file_name)``
     - ``Paragraph(Path(file_name).read_text(encoding="utf-8"))``

What changes in the output
--------------------------

- Sections start at ``##`` under a title, so the title is the only level 1 heading.
- There is exactly one blank line between blocks.
- Bullet lists are indented with 2 spaces and numbered lists with 3, instead of 4.
- The title of the document uses ``#``, instead of a line of ``=``.
- ``Text`` escapes data. ``MdUtils`` never escapes anything.

Before and after
----------------

Each example prints the document, first with ``MdUtils`` and then with ``mdutils.elements``.

.. code-block:: python

    from mdutils import Html, MdUtils
    from mdutils.elements import (
        Bold, BulletList, Code, CodeBlock, Document, Image, Italic, Link, Paragraph, Section, Table, TableOfContents,
        TaskList,
    )

Headings and the table of contents
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

    md = MdUtils(file_name="report", title="Report")
    md.new_header(level=1, title="Results")
    md.new_header(level=2, title="Unit")
    md.new_header(level=1, title="Appendix", add_table_of_contents="n")
    md.new_table_of_contents(table_title="Contents", depth=2)
    print(md.get_md_text())

.. code-block:: markdown

    Report
    ======

    Contents
    ========

    * [Results](#results)
    	* [Unit](#unit)

    # Results

    ## Unit

    # Appendix

.. code-block:: python

    with Document(title="Report") as doc:
        with Section("Contents", toc=False):
            TableOfContents()
        with Section("Results"):
            Section("Unit")
        Section("Appendix", toc=False)
    print(doc)

.. code-block:: markdown

    # Report

    ## Contents

    - [Results](#results)
      - [Unit](#unit)

    ## Results

    ### Unit

    ## Appendix

Paragraphs and formatting
~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

    md = MdUtils(file_name="report")
    md.new_paragraph("Everything passed.", bold_italics_code="b")
    md.new_paragraph("See ")
    md.write("the log", bold_italics_code="i")
    md.write(" of ")
    md.write("a65cb8b", bold_italics_code="c")
    print(md.get_md_text())

.. code-block:: markdown

    **Everything passed.**

    See *the log* of ``a65cb8b``

.. code-block:: python

    with Document() as doc:
        Paragraph(Bold("Everything passed."))
        Paragraph(f"See {Italic('the log')} of {Code('a65cb8b')}")
    print(doc)

.. code-block:: markdown

    **Everything passed.**

    See *the log* of `a65cb8b`

.. note::

   On Python 3.14 and later, a triple-quoted template string (``t"..."``) can be used when a value spans several
   lines. Its literal parts are dedented before the values are inserted, so the indentation of the value is left alone.

Tables
~~~~~~

There are no rows and columns to count: the header is a list, and each row is another.

.. code-block:: python

    results = {"unit": 0, "integration": 2}

    cells = ["Suite", "Failed"]
    for suite, failed in results.items():
        cells.extend([suite, str(failed)])
    md = MdUtils(file_name="report")
    md.new_table(columns=2, rows=len(results) + 1, text=cells, text_align="left")
    print(md.get_md_text())

.. code-block:: markdown

    |Suite|Failed|
    | :--- | :--- |
    |unit|0|
    |integration|2|

.. code-block:: python

    with Document() as doc:
        Table(["Suite", "Failed"], results.items(), align="left")
    print(doc)

.. code-block:: markdown

    | Suite | Failed |
    | :--- | :--- |
    | unit | 0 |
    | integration | 2 |

Lists
~~~~~

A checked item is a tuple, instead of a string that starts with ``x``.

.. code-block:: python

    md = MdUtils(file_name="report")
    md.new_list(["Fruit", ["Apple", "Pear"], "Bread"])
    md.new_checkbox_list(["Write", "x Test"])
    print(md.get_md_text())

.. code-block:: markdown

    - Fruit
        - Apple
        - Pear
    - Bread

    - [ ] Write
    - [x] Test

.. code-block:: python

    with Document() as doc:
        BulletList(["Fruit", ["Apple", "Pear"], "Bread"])
        TaskList(["Write", ("Test", True)])
    print(doc)

.. code-block:: markdown

    - Fruit
      - Apple
      - Pear
    - Bread

    - [ ] Write
    - [x] Test

Code, links and images
~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

    md = MdUtils(file_name="report")
    md.insert_code("pip install mdutils", language="bash")
    md.new_paragraph("See " + md.new_reference_link("https://example.com", "the site", reference_tag="1"))
    md.new_paragraph(md.new_inline_image("Logo", "logo.png"))
    md.new_paragraph(Html.image("logo.png", size="200"))
    print(md.get_md_text())

.. code-block:: markdown

    ```bash
    pip install mdutils
    ```

    See [the site][1]

    ![Logo](logo.png)

    <img src="logo.png" width="200"/>

    [1]: https://example.com

.. code-block:: python

    with Document() as doc:
        CodeBlock("pip install mdutils", language="bash")
        Paragraph(f"See {Link('the site', 'https://example.com')}")
        Paragraph(Image("Logo", "logo.png"))
        Paragraph(Image("Logo", "logo.png", width=200))
    print(doc)

.. code-block:: markdown

    ```bash
    pip install mdutils
    ```

    See [the site](https://example.com)

    ![Logo](logo.png)

    <img src="logo.png" alt="Logo" width="200">

Markers
~~~~~~~

A marker keeps a place for text that you know later. With elements, create the container first and fill it later:
anything can go in it until the document is written.

.. code-block:: python

    md = MdUtils(file_name="report")
    marker = md.create_marker("summary")
    failed = 0
    for suite in ["unit", "integration"]:
        md.new_paragraph(f"Suite {suite}.")
        failed += 1
    md.file_data_text = md.place_text_using_marker(f"{failed} suites failed.", marker)
    print(md.get_md_text())

.. code-block:: markdown

    2 suites failed.

    Suite unit.

    Suite integration.

.. code-block:: python

    from mdutils.elements import Container

    with Document() as doc:
        summary = Container()
        failed = 0
        for suite in ["unit", "integration"]:
            Paragraph(f"Suite {suite}.")
            failed += 1
        with summary:
            Paragraph(f"{failed} suites failed.")
    print(doc)

.. code-block:: markdown

    2 suites failed.

    Suite unit.

    Suite integration.

A complete script
-----------------

This is how a script that writes a list of exercises looks with each one. It is based on the generator of
`numpy-100 <https://github.com/rougier/numpy-100>`_.

.. code-block:: python

    exercises = [
        ("Import numpy", "import … as …", "import numpy as np"),
        ("Create a null vector", "np.zeros", "Z = np.zeros(10)\nprint(Z)"),
    ]

    md = MdUtils(file_name="exercises", title="Exercises")
    for number, (question, hint, answer) in enumerate(exercises, 1):
        md.new_header(title=f"{number}. {question}", level=2, add_table_of_contents="n")
        md.write(f"`{hint}`")
        md.insert_code(answer, language="python")
    md.create_md_file()
    print(md.get_md_text())

.. code-block:: markdown

    Exercises
    =========

    ## 1. Import numpy
    `import … as …`

    ```python
    import numpy as np
    ```
    ## 2. Create a null vector
    `np.zeros`

    ```python
    Z = np.zeros(10)
    print(Z)
    ```

.. code-block:: python

    with Document(title="Exercises") as doc:
        for number, (question, hint, answer) in enumerate(exercises, 1):
            with Section(f"{number}. {question}"):
                Paragraph(Code(hint))
                CodeBlock(answer, language="python")
    doc.write("exercises.md")
    print(doc)

.. code-block:: markdown

    # Exercises

    ## 1. Import numpy

    `import … as …`

    ```python
    import numpy as np
    ```

    ## 2. Create a null vector

    `np.zeros`

    ```python
    Z = np.zeros(10)
    print(Z)
    ```
