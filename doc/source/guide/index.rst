Guide to mdutils.elements
=========================

``mdutils.elements`` builds a document from elements, nested with ``with`` blocks. The indentation of the code follows
the outline of the document, and heading levels, blank lines, escaping and the table of contents need no manual work.
It is new in mdutils 2.0.

Use ``Document`` for new projects. If you already use ``MdUtils``, it keeps working in 2.x, and you can move
:doc:`step by step <migration>`.

.. code-block:: python

    from mdutils.elements import Alert, Bold, Document, Paragraph, Section, Table, TableOfContents

    with Document(title="Nightly report") as doc:
        TableOfContents()
        with Section("Summary"):
            Paragraph(f"Overall result: {Bold('1 failed')}.")
            Table(["Suite", "Failed"], [["unit", 1], ["integration", 0]], align=["left", "right"])
        with Section("Failures"):
            with Section("unit"):
                with Alert("warning"):
                    Paragraph("`test_login` failed twice this week.")

    print(doc)

.. code-block:: markdown

    # Nightly report

    - [Summary](#summary)
    - [Failures](#failures)
      - [unit](#unit)

    ## Summary

    Overall result: **1 failed**.

    | Suite | Failed |
    | :--- | ---: |
    | unit | 1 |
    | integration | 0 |

    ## Failures

    ### unit

    > [!WARNING]
    > `test_login` failed twice this week.

Write it to a file with ``doc.write("report.md")``.

How it works
------------

- **Blocks**, such as ``Paragraph``, ``Table`` or ``Section``, attach to the ``with`` that is open when you create them.
  A block created outside any ``with`` doesn't show up until you add it to one.
- **Inline elements**, such as ``Bold``, ``Code`` or ``Link``, are text. Use them inside a block, for example in an
  f-string. On their own they don't show up.
- **Strings are Markdown** and are used as they are. Wrap text you don't control in ``Text``, which escapes it.

.. toctree::
   :maxdepth: 2

   elements
   advanced
   migration

The reference of every class is in :doc:`../mdutils.elements`.
