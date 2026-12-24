Examples of each element
========================

The examples on this page use these imports:

.. code-block:: python

    from mdutils.elements import (
        Alert, Aligned, Bold, BulletList, Code, CodeBlock, Details, Divider, Document, Image, Italic, Item, Link,
        NumberedList, Paragraph, Quote, Section, Strike, Table, TableOfContents, TaskList, Text,
    )

Document and sections
---------------------

The level of a heading comes from how deep its section is. Sections start at ``##`` when the document has a title,
and at ``#`` when it doesn't.

.. code-block:: python

    with Document(title="Report") as doc:
        with Section("Failures"):
            with Section("unit"):
                Paragraph("None.")

    print(doc)

.. code-block:: markdown

    # Report

    ## Failures

    ### unit

    None.

``print(doc)`` and ``str(doc)`` give the Markdown, and ``doc.write("report.md")`` writes it to a file.

Which level am I at?
~~~~~~~~~~~~~~~~~~~~

In a long ``with`` it can be hard to see how deep a section is. Put each part of the document in a function, so that the
structure stays in one place. The functions don't need to know their level:

.. code-block:: python

    def failures():
        with Section("Failures"):
            Paragraph("None.")

    def results():
        with Section("Results"):
            failures()

    with Document(title="Report") as doc:
        results()

    print(doc)

.. code-block:: markdown

    # Report

    ## Results

    ### Failures

    None.

To check the levels, print the document.

Paragraphs and inline elements
------------------------------

.. code-block:: python

    with Document() as doc:
        Paragraph("Plain strings are **Markdown**.")
        Paragraph(f"{Bold('Bold')}, {Italic('italic')}, {Strike('removed')}, {Code('code')}, {Bold(Italic('both'))}.")
        Paragraph(f"See {Link('the project', 'https://github.com/didix21/mdutils')}.")
        Paragraph("""
            The indentation of a triple-quoted string is removed.

            A blank line starts another paragraph.
        """)

    print(doc)

.. code-block:: markdown

    Plain strings are **Markdown**.

    **Bold**, *italic*, ~~removed~~, `code`, ***both***.

    See [the project](https://github.com/didix21/mdutils).

    The indentation of a triple-quoted string is removed.

    A blank line starts another paragraph.

.. note::

   On Python 3.14 and later, a triple-quoted template string (``t"..."``) can be passed to ``Paragraph`` or
   ``CodeBlock``. mdutils removes the indentation from its literal parts before it inserts the values, so a multi-line
   value does not prevent the cleanup.

Text you don't control
----------------------

``Text`` escapes the characters that would change the output. Use it for names, user input and other data.

.. code-block:: python

    name = "test_*_slow | <b>"

    with Document() as doc:
        Paragraph(f"Failed: {Text(name)}")

    print(doc)

.. code-block:: markdown

    Failed: test\_\*\_slow \| \<b>

Tables
------

A cell can be a string, an inline element or any other value. ``align`` is ``"left"``, ``"center"`` or ``"right"`` for
all the columns, or a list with one for each. The members of ``Align`` work too.

.. code-block:: python

    with Document() as doc:
        Table(["Suite", "Failed"], [["unit", 0], [Code("a|b"), 2]], align=["left", "right"])

    print(doc)

.. code-block:: markdown

    | Suite | Failed |
    | :--- | ---: |
    | unit | 0 |
    | `a\|b` | 2 |

Lists
-----

A Python list inside another is a nested list, under the item before it.

.. code-block:: python

    with Document() as doc:
        BulletList(["Fruit", ["Apple", "Pear"], "Bread"])
        NumberedList(["Download", "Unpack"], start=3)
        TaskList(["Write", ("Test", True)])

    print(doc)

.. code-block:: markdown

    - Fruit
      - Apple
      - Pear
    - Bread

    3. Download
    4. Unpack

    - [ ] Write
    - [x] Test

Use ``Item`` to put blocks, or another kind of list, inside an item:

.. code-block:: python

    with Document() as doc:
        with NumberedList():
            with Item("Install it:"):
                CodeBlock("pip install mdutils", language="bash")
            with Item("Then:"):
                BulletList(["Import it.", "Run it."])

    print(doc)

.. code-block:: markdown

    1. Install it:

       ```bash
       pip install mdutils
       ```

    2. Then:
       - Import it.
       - Run it.

Code
----

The code is shown as it is, even when it has backticks. The indentation of a triple-quoted string is removed.

.. code-block:: python

    with Document() as doc:
        CodeBlock("""
            def add(a, b):
                return a + b
        """, language="python")

    print(doc)

.. code-block:: markdown

    ```python
    def add(a, b):
        return a + b
    ```

Images
------

``Image`` is inline, so it needs a paragraph.

.. code-block:: python

    with Document() as doc:
        Paragraph(Image("Build status", "badge.svg"))

    print(doc)

.. code-block:: markdown

    ![Build status](badge.svg)

With a ``width`` or a ``height``, in pixels or as a percentage, the image is written as HTML. ``Aligned`` aligns images
and any other block:

.. code-block:: python

    with Document() as doc:
        with Aligned("center"):
            Paragraph(Image("Logo", "logo.png", width=200))
            Paragraph("The logo of the project.")

    print(doc)

.. code-block:: markdown

    <div align="center">

    <img src="logo.png" alt="Logo" width="200">

    The logo of the project.

    </div>

Put a caption in its own paragraph, as here. Markdown isn't rendered in the line right after an image with a size.

Quotes, alerts and details
--------------------------

GitHub shows alerts with a color and an icon, and hides the content of ``Details`` until the reader opens it.

.. code-block:: python

    with Document() as doc:
        Quote("Simple is better than complex.")
        Alert("warning", "3 tests failed.")
        with Details("Log"):
            CodeBlock("AssertionError")

    print(doc)

.. code-block:: markdown

    > Simple is better than complex.

    > [!WARNING]
    > 3 tests failed.

    <details>
    <summary>Log</summary>

    ```
    AssertionError
    ```

    </details>

For more than a sentence, use ``Quote`` and ``Alert`` in a ``with``. The blank lines between blocks are part of
Markdown, and readers don't see them. To break a line inside a paragraph, end it with a backslash:

.. code-block:: python

    with Document() as doc:
        with Alert("warning", "3 tests failed:"):
            BulletList(["unit", "integration"])
            Paragraph(r"""
                They also failed yesterday.\
                See the log.
            """)

    print(doc)

.. code-block:: markdown

    > [!WARNING]
    > 3 tests failed:
    >
    > - unit
    > - integration
    >
    > They also failed yesterday.\
    > See the log.

For a renderer that doesn't have alerts, use ``Document(flavor="commonmark")``: they become quotes. See
`Outside GitHub`_ for the other elements.

Table of contents
-----------------

It goes where you create it, and it includes the sections that come later. ``toc=False`` leaves a section out.

.. code-block:: python

    with Document(title="Report") as doc:
        TableOfContents(depth=1)
        with Section("Summary"):
            Section("Totals")
        Section("Appendix", toc=False)
        Divider()

    print(doc)

.. code-block:: markdown

    # Report

    - [Summary](#summary)

    ## Summary

    ### Totals

    ## Appendix

    ***

Outside GitHub
--------------

Most elements are plain CommonMark. These need something else from the renderer:

.. list-table::
   :header-rows: 1

   * - Element
     - Uses
     - Outside GitHub
   * - ``Alert``
     - GitHub syntax
     - With ``flavor="commonmark"``, it's a quote that starts with the kind in bold.
   * - ``Table``, ``Strike``, ``TaskList``
     - GitHub Flavored Markdown extensions
     - Widely supported, but not part of CommonMark. A line break in a cell is HTML (``<br>``).
   * - ``TableOfContents``
     - Links to the anchors that GitHub generates
     - Some links can fail if the renderer builds anchors in another way.
   * - ``Details``, ``Aligned``, ``Image`` with a size
     - HTML
     - Work where HTML is allowed.
   * - The rest
     - CommonMark
     - Work everywhere.

``flavor`` only changes ``Alert``. The other elements are written in the same way with both values.

What Markdown can't do
----------------------

There is no element for the color or the size of text: GitHub and other renderers remove both. For text that is a bit
smaller, GitHub keeps ``<sub>``, which you can write in any string:

.. code-block:: python

    with Document() as doc:
        Paragraph("<sub>Updated every night.</sub>")

    print(doc)

.. code-block:: markdown

    <sub>Updated every night.</sub>
