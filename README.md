# mdutils
![Build Status](https://github.com/didix21/mdutils/actions/workflows/main.yml/badge.svg)
[![Documentation Status](https://readthedocs.org/projects/mdutils/badge/?version=latest)](http://mdutils.readthedocs.io/en/latest/?badge=latest)
[![codecov](https://codecov.io/gh/didix21/mdutils/branch/master/graph/badge.svg?token=0DN72Z1B6V)](https://codecov.io/gh/didix21/mdutils)

> [!NOTE]
> **mdutils 2.0 is in development on this branch.** It adds [`mdutils.elements`](https://github.com/didix21/mdutils/issues/159),
> a new way to build documents with `with` blocks. It needs Python 3.11 or later and has breaking changes.
> For the stable version, use `pip install mdutils`. You can follow the progress in the
> [v2.0.0 milestone](https://github.com/didix21/mdutils/milestone/2).

Table of Contents
=================
- [Overview](#overview)
- [Features](#features)
    - [Writing and Reading Files](#writing-and-reading-files)
    - [Markdown](#markdown)
- [Build documents with elements](#build-documents-with-elements)
- [Installation](#installation)
- [Agent Skill](#agent-skill)
- [Agent Instructions](#agent-instructions)
- [mdutils.elements Example](#mdutilselements-example)

Overview
=======
This Python package contains a set of basic tools that can help to create a markdown file while running a Python code.
Thus, if you are executing a Python code and you save the result in a text file, Why not format it? So
using files such as Markdown can give a great look to those results. In this way, mdutils will make things easy for
creating Markdown files.

- Project Homepage: https://github.com/didix21/mdutils
- Download Page: https://pypi.python.org/pypi/mdutils
- Documentation: http://mdutils.readthedocs.io/en/latest/

**New project?** Use `Document` from [`mdutils.elements`](#build-documents-with-elements), new in 2.0.
**Already using `MdUtils`?** It keeps working in 2.x, and you can [move step by step](./doc/source/guide/migration.rst).

MIT License, (C) 2018 Dídac Coll <didaccoll_93@hotmail.com>

Features
========
These are the following available features:

Writing and Reading Files
-------------------------
- Write and Read Markdown files.
- Append data to the end of a Markdown file.

Markdown
--------
- Give format to the text: **bold**, _italics_, `code`...
- Align text.
- Add headers of levels 1 til 6 (atx style) or 1 and 2 (setext style).
- Create tables.
- Create a table of contents.
- Add Links.
- Add Lists.
- Add Markdown Images.
- Add Html Images.

**NOTE:** some available features will depend on which CSS you are using. For example, GitHub does not allow to give color to text.

Build documents with elements
=============================
`mdutils.elements`, new in 2.0, builds a document from elements nested with `with` blocks. Heading levels, blank lines, the
table of contents and escaping need no manual work:

```python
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
```

It prints:

````markdown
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
````

Use `doc.write("report.md")` to write it to a file. There is a [longer example](#mdutilselements-example) at the end of this
page. Learn more in the guide:

- [Examples of each element](./doc/source/guide/elements.rst)
- [Advanced examples](./doc/source/guide/advanced.rst): reports from data, reusable components and your own elements
- [Migrating from `MdUtils`](./doc/source/guide/migration.rst), all at once or step by step with `MdUtils.add()`

For `MdUtils`, see its [example script](./doc/source/examples/Example_Python.py) and
[what it writes](./doc/source/examples/Example_Markdown.md).

Installation
============

Pip
---
Use pip to install mdutils:
```bash
$ pip install mdutils
```

Poetry
------
Use poetry to install mdutils:
```bash
$ poetry add mdutils
```

Agent Skill
===========
Do you write code with an AI agent, such as Claude Code, Codex or Cursor? Install the mdutils skill in your project, so that the
agent knows how to use the library:
```bash
$ npx skills add didix21/mdutils
```
It covers `MdUtils` in 1.x and `mdutils.elements` in 2.x, and tells the agent to check which version you have.

Agent Instructions
==================
If you are an AI agent helping with this repository, read [`AGENTS.md`](./AGENTS.md) before making changes and read [`CONTRIBUTING.md`](./CONTRIBUTING.md) before opening issues or PRs.

# mdutils.elements Example

This document was created with `mdutils.elements`. Every example shows its code first, and then what
the code creates.

- [Create a document](#create-a-document)
- [Sections](#sections)
- [Text](#text)
  - [Paragraphs](#paragraphs)
  - [Text you don't control](#text-you-dont-control)
- [Tables](#tables)
- [Links](#links)
- [Lists](#lists)
  - [Bullet lists](#bullet-lists)
  - [Numbered lists](#numbered-lists)
  - [Task lists](#task-lists)
  - [Blocks and other lists in an item](#blocks-and-other-lists-in-an-item)
- [Images](#images)
  - [Size and alignment](#size-and-alignment)
- [Quotes, alerts and details](#quotes-alerts-and-details)

## Create a document

Create elements inside the `with` of a document, and write it at the end:

```python
from mdutils.elements import Document, Paragraph

with Document(title="Report") as doc:
    Paragraph("All good.")

doc.write("report.md")
```

## Sections

```python
with Section("A section", toc=False):
    Paragraph("Its level comes from how deep it is.")
    with Section("A section inside it"):
        Paragraph("So this one is one level deeper.")
```

### A section

Its level comes from how deep it is.

#### A section inside it

So this one is one level deeper.

## Text

### Paragraphs

```python
Paragraph("A paragraph is Markdown, so you can write **bold** or `code` in it.")
Paragraph(f"Or use elements: {Bold('bold')}, {Italic('italic')}, {Strike('removed')} and {Code('code')}.")
Paragraph(f"""
    A long text can be triple-quoted. Its indentation is removed.

    A blank line starts another paragraph, with {Bold(Italic('bold and italic'))} text.
""")
```

A paragraph is Markdown, so you can write **bold** or `code` in it.

Or use elements: **bold**, *italic*, ~~removed~~ and `code`.

A long text can be triple-quoted. Its indentation is removed.

A blank line starts another paragraph, with ***bold and italic*** text.

### Text you don't control

```python
name = "test_*_slow"
Paragraph(f"{Text(name)} shows the asterisk, instead of starting italic text.")
```

test\_\*\_slow shows the asterisk, instead of starting italic text.

## Tables

```python
rows = [[f"Item {x}", f"Description of item {x}", x] for x in range(3)]
Table(["Item", "Description", "Data"], rows, align=["left", "center", "right"])
```

| Item | Description | Data |
| :--- | :---: | ---: |
| Item 0 | Description of item 0 | 0 |
| Item 1 | Description of item 1 | 1 |
| Item 2 | Description of item 2 | 2 |

## Links

```python
BulletList([
    f"A link: {Link('mdutils', URL)}",
    f"In bold: {Bold(Link('mdutils', URL))}",
    f"As code: {Link(Code('mdutils'), URL)}",
    f"With a title: {Link('mdutils', URL, title='The project on GitHub')}",
])
```

- A link: [mdutils](https://github.com/didix21/mdutils)
- In bold: **[mdutils](https://github.com/didix21/mdutils)**
- As code: [`mdutils`](https://github.com/didix21/mdutils)
- With a title: [mdutils](https://github.com/didix21/mdutils "The project on GitHub")

## Lists

### Bullet lists

```python
BulletList(["Item 1", "Item 2", ["Item 2.1", "Item 2.2", ["Item 2.2.1"]], "Item 3"])
```

- Item 1
- Item 2
  - Item 2.1
  - Item 2.2
    - Item 2.2.1
- Item 3

### Numbered lists

```python
NumberedList(["Item 1", "Item 2", ["Item 2.1", "Item 2.2"], "Item 3"])
```

1. Item 1
2. Item 2
   1. Item 2.1
   2. Item 2.2
3. Item 3

### Task lists

```python
TaskList(["To do", ("Done", True), ["Also to do", ("Also done", True)]])
```

- [ ] To do
- [x] Done
  - [ ] Also to do
  - [x] Also done

### Blocks and other lists in an item

```python
with NumberedList():
    with Item("Install it:"):
        CodeBlock("pip install mdutils", language="bash")
    with Item("Then:"):
        BulletList(["Import it.", "Run it."])
    Item("Done.")
```

1. Install it:

   ```bash
   pip install mdutils
   ```

2. Then:
   - Import it.
   - Run it.

3. Done.

## Images

```python
Paragraph(Image("Snow trees", TREES))
```

![Snow trees](./doc/source/images/photo-of-snow-covered-trees.jpg)

### Size and alignment

```python
with Aligned("center"):
    Paragraph(Image("Sunset", SUNSET, width=300, height=200))
```

<div align="center">

<img src="./doc/source/images/sunset.jpg" alt="Sunset" width="300" height="200">

</div>

## Quotes, alerts and details

```python
Quote("Simple is better than complex.")
Alert("tip", "GitHub shows alerts with a color and an icon.")
with Details("Click to see the log"):
    CodeBlock("ok", language="text")
```

> Simple is better than complex.

> [!TIP]
> GitHub shows alerts with a color and an icon.

<details>
<summary>Click to see the log</summary>

```text
ok
```

</details>
