Advanced examples
=================

The examples on this page use these imports:

.. code-block:: python

    from contextlib import contextmanager
    from dataclasses import dataclass
    from functools import wraps

    from mdutils.elements import (
        HEADINGS, Alert, Block, Bold, BulletList, Code, CodeBlock, Container, Details, Document, InlineElement, Item,
        NumberedList, Paragraph, Section, StateKey, Table, Text, detached,
    )

A report from data
------------------

Loops and conditions are plain Python:

.. code-block:: python

    suites = {
        "unit": {"passed": 120, "failed": {"test_*_slow": "AssertionError: 2 != 3"}},
        "integration": {"passed": 32, "failed": {}},
    }

    with Document(title="Test report") as doc:
        Table(
            ["Suite", "Passed", "Failed"],
            [[name, suite["passed"], len(suite["failed"])] for name, suite in suites.items()],
            align=["left", "right", "right"],
        )
        for name, suite in suites.items():
            if suite["failed"]:
                with Section(name):
                    for test, log in suite["failed"].items():
                        Paragraph(Bold(Text(test)))
                        with Details("Log"):
                            CodeBlock(log, language="text")

    print(doc)

.. code-block:: markdown

    # Test report

    | Suite | Passed | Failed |
    | :--- | ---: | ---: |
    | unit | 120 | 1 |
    | integration | 32 | 0 |

    ## unit

    **test\_\*\_slow**

    <details>
    <summary>Log</summary>

    ```text
    AssertionError: 2 != 3
    ```

    </details>

Lists from data
---------------

A list takes any number of ``Item``, so you can prepare them first and mix them with strings:

.. code-block:: python

    names = ["Ana", "Leo"]
    items = [Item(Bold(name)) for name in names]

    with Document() as doc:
        BulletList(["Everyone:", *items])

    print(doc)

.. code-block:: markdown

    - Everyone:
    - **Ana**
    - **Leo**

For several levels, open a list and create its items in a loop. Here each row is a name, and what goes under it:

.. code-block:: python

    matrix = [["Backend", "API", "Worker"], ["Frontend", "Web"], ["Docs"]]

    with Document() as doc:
        with BulletList():
            for name, *children in matrix:
                with Item(Bold(name)):
                    NumberedList(children)

    print(doc)

.. code-block:: markdown

    - **Backend**
      1. API
      2. Worker
    - **Frontend**
      1. Web
    - **Docs**

An item can hold any block, such as code or a table:

.. code-block:: python

    with Document() as doc:
        with NumberedList():
            with Item("Run the tests:"):
                CodeBlock("pytest", language="bash")
            with Item("Compare the results:"):
                Table(["Suite", "Failed"], [["unit", 0]])

    print(doc)

.. code-block:: markdown

    1. Run the tests:

       ```bash
       pytest
       ```

    2. Compare the results:

       | Suite | Failed |
       | --- | --- |
       | unit | 0 |

Joining inline elements
-----------------------

``str.join`` only takes strings, so convert the elements:

.. code-block:: python

    files = ["a.py", "b.py"]

    with Document() as doc:
        Paragraph("Changed: ", ", ".join(str(Code(file)) for file in files))

    print(doc)

.. code-block:: markdown

    Changed: `a.py`, `b.py`

.. _reusable-components:

Reusable components
-------------------

**A function** is all you need. What it creates attaches wherever you call it, and its sections take their level from
there:

.. code-block:: python

    def failure(test, log):
        with Section(Text(test)):
            CodeBlock(log, language="text")

    with Document(title="Report") as doc:
        with Section("Failures"):
            failure("test_login", "AssertionError")

    print(doc)

.. code-block:: markdown

    # Report

    ## Failures

    ### test_login

    ```text
    AssertionError
    ```

**A context manager** wraps the content of whoever uses it, for example with a fixed start and end:

.. code-block:: python

    @contextmanager
    def reviewed_section(title, reviewer):
        with Section(title) as section:
            yield section
            Paragraph(f"Reviewed by {Text(reviewer)}.")

    with Document() as doc:
        with reviewed_section("Results", "Ana"):
            Paragraph("All good.")

    print(doc)

.. code-block:: markdown

    # Results

    All good.

    Reviewed by Ana.

**A decorator** can open a section around a function. The title is fixed when you define the function, and the
indentation no longer shows the outline of the document, so prefer the other two when they are enough:

.. code-block:: python

    def in_section(title):
        def decorate(function):
            @wraps(function)
            def wrapper(*args, **kwargs):
                with Section(title):
                    return function(*args, **kwargs)
            return wrapper
        return decorate

    @in_section("Summary")
    def summary(total):
        Paragraph(f"{total} tests ran.")

    with Document() as doc:
        summary(152)

    print(doc)

.. code-block:: markdown

    # Summary

    152 tests ran.

Placing elements later
----------------------

Inside ``detached()``, elements attach to nothing. Place them with ``add()`` when you know where they go. An element
has only one place in a document.

.. code-block:: python

    with Document() as doc:
        with detached():
            with Alert("note") as summary:
                Paragraph("Everything passed.")
        Paragraph("The long part.")
        doc.add(summary)

    print(doc)

.. code-block:: markdown

    The long part.

    > [!NOTE]
    > Everything passed.

Your own elements
-----------------

A block is a class with a ``render`` method that returns Markdown. The blank lines around it are added for you:

.. code-block:: python

    @dataclass
    class Mermaid(Block):
        diagram: str

        def render(self, ctx):
            return f"```mermaid\n{self.diagram}\n```"

    with Document() as doc:
        Mermaid("graph LR; A-->B")

    print(doc)

.. code-block:: markdown

    ```mermaid
    graph LR; A-->B
    ```

A ``Container`` holds other blocks. ``ctx.render(self.children)`` gives their Markdown. This one is a tab of Material
for MkDocs:

.. code-block:: python

    @dataclass(eq=False)
    class Tab(Container):
        title: str

        def render(self, ctx):
            content = ctx.render(self.children).replace("\n", "\n    ")
            return f'=== "{self.title}"\n\n    {content}'

    with Document() as doc:
        with Tab("Python"):
            CodeBlock("print(1)", language="python")

    print(doc)

.. code-block:: markdown

    === "Python"

        ```python
        print(1)
        ```

Elements that need the rest of the document
-------------------------------------------

Two methods of the render context connect elements to each other:

- ``ctx.state(key)`` is a value that the elements share while a document renders. Each ``StateKey`` has its own.
- ``ctx.defer(function)`` leaves a place for text that is known only at the end, and calls the function then.

With both you can write footnotes. The notes are collected in order, and ``Footnotes`` shows them all, even the ones
that come after it. Pass a ``Footnote`` as a part of a paragraph, not in an f-string, because an f-string turns it into
text before the document renders:

.. code-block:: python

    NOTES: StateKey[list[str]] = StateKey("footnotes", list)

    @dataclass(frozen=True)
    class Footnote(InlineElement):
        text: str

        def __str__(self):
            return f"({self.text})"  # Outside a document there is nowhere to put the note.

        def render(self, ctx):
            notes = ctx.state(NOTES)
            notes.append(self.text)
            return f"[^{len(notes)}]"

    class Footnotes(Block):
        def render(self, ctx):
            return ctx.defer(lambda: "\n".join(f"[^{n}]: {text}" for n, text in enumerate(ctx.state(NOTES), 1)))

    with Document() as doc:
        Paragraph("It is fast", Footnote("Measured in 2026."), " and small", Footnote("40 kB."), ".")
        Footnotes()

    print(doc)

.. code-block:: markdown

    It is fast[^1] and small[^2].

    [^1]: Measured in 2026.
    [^2]: 40 kB.

``HEADINGS`` is the state with the headings of the document. This element links to a section, wherever it is, with the
anchor that GitHub gives it:

.. code-block:: python

    @dataclass(frozen=True)
    class SectionLink(InlineElement):
        section: Section

        def __str__(self):
            return str(self.section.title)

        def render(self, ctx):
            def link():
                for heading in ctx.state(HEADINGS):
                    if heading.element is self.section:
                        return f"[{heading.title}](#{heading.anchor})"
                raise ValueError(f"The section {self.section.title!r} is not in the document")
            return ctx.defer(link)

    with detached():
        details = Section("Known issues")

    with Document() as doc:
        Paragraph("Read ", SectionLink(details), " first.")
        doc.add(details)

    print(doc)

.. code-block:: markdown

    Read [Known issues](#known-issues) first.

    # Known issues
