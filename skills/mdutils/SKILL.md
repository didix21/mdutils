---
name: mdutils
description: Write Markdown files from Python with the mdutils library. Use when code imports mdutils, when the user asks for mdutils, or to migrate from MdUtils to mdutils.elements. Covers versions 1.x (MdUtils) and 2.x (Document), which have different APIs.
license: MIT
---

# mdutils

mdutils builds Markdown documents from Python: reports, READMEs, tables, lists. It has two APIs, and the installed version
decides which ones you can use.

## 1. Check the version first

Run this with the Python of the project, for example its virtual environment:

```bash
python -c "from importlib.metadata import version; print(version('mdutils'))"
```

| Installed | What to use |
| --- | --- |
| 1.x | `MdUtils`. Read [references/mdutils-class.md](references/mdutils-class.md). `mdutils.elements` doesn't exist |
| 2.x, new code | `Document`, from `mdutils.elements`: the rest of this page |
| 2.x, code that already uses `MdUtils` | Keep `MdUtils`, which still works, unless the user wants to migrate. Read [references/mdutils-class.md](references/mdutils-class.md) |
| Not installed | Install it as the project does with its other dependencies, and check the version you got |

Check also the version that the project declares, for example in `pyproject.toml`: code for 2.x needs `mdutils>=2`.
Don't upgrade from 1.x to 2.x without asking the user: 2.0 needs Python 3.11 or later and has breaking changes.

## 2. Build a document (2.x)

An element created inside a `with` block attaches to it. The nesting is the outline of the document:

```python
from mdutils.elements import Alert, Bold, CodeBlock, Document, Paragraph, Section, Table, TableOfContents

with Document(title="Nightly report") as doc:
    TableOfContents()
    with Section("Summary"):
        Paragraph(f"Result: {Bold('1 failed')}.")
        Table(["Suite", "Failed"], [["unit", 1], ["integration", 0]], align=["left", "right"])
    with Section("Failures"):
        with Section("unit"):
            Alert("warning", "It also failed yesterday.")
            CodeBlock("AssertionError: 2 != 3", language="text")

print(doc)
```

````markdown
# Nightly report

- [Summary](#summary)
- [Failures](#failures)
  - [unit](#unit)

## Summary

Result: **1 failed**.

| Suite | Failed |
| :--- | ---: |
| unit | 1 |
| integration | 0 |

## Failures

### unit

> [!WARNING]
> It also failed yesterday.

```text
AssertionError: 2 != 3
```
````

`str(doc)` returns the Markdown. `doc.write("report.md")` writes the file, and replaces it if it exists.

## Elements

Blocks, which attach to the `with` they are in:

| Element | Notes |
| --- | --- |
| `Document(title=None, flavor="github")` | `flavor="commonmark"` for renderers without alerts |
| `Section(title, toc=True)` | The nesting gives the level. `toc=False` leaves it out of the table of contents |
| `TableOfContents(depth=...)` | Goes where you create it, and includes later sections |
| `Paragraph(*parts)` | Text and inline elements |
| `Table(header, rows, align=None)` | `align`: `"left"`, `"center"`, `"right"`, or a list with one for each column |
| `BulletList(items)`, `NumberedList(items, start=1)` | A list inside `items` is nested under the item before it |
| `TaskList(items)` | `("Done", True)` is a checked item |
| `Item(text)` | In the `with` of a list, for items that hold blocks |
| `CodeBlock(code, language="")` | |
| `Quote(text)`, `Alert(kind, text)` | `kind`: `"note"`, `"tip"`, `"important"`, `"warning"`, `"caution"`. Use `with` for more content |
| `Details(summary)` | Collapsed content, in a `with` |
| `Aligned("center")` | Aligns what is in its `with` |
| `Divider()` | |
| `Markdown(text)` | Existing Markdown, such as `path.read_text(encoding="utf-8")`. The table of contents includes its headings |

Inline elements, which go inside a paragraph, a cell, an item or an f-string: `Bold`, `Italic`, `Strike`, `Code`,
`Link(text, url)`, `Image(alt, src, width=None, height=None)` and `Text`.

```python
from mdutils.elements import (
    BulletList, Code, CodeBlock, Document, Image, Item, Link, NumberedList, Paragraph, TaskList, Text,
)

with Document() as doc:
    Paragraph(f"See {Link('the log', 'https://example.com')} of {Text('test_*_slow')}.")
    Paragraph(Image("Logo", "logo.png", width=200))
    BulletList(["Fruit", ["Apple", "Pear"], "Bread"])
    TaskList(["Write", ("Test", True)])
    with NumberedList():
        with Item("Install it:"):
            CodeBlock("pip install mdutils", language="bash")
        Item(f"Run {Code('main.py')}.")

print(doc)
```

````markdown
See [the log](https://example.com) of test\_\*\_slow.

<img src="logo.png" alt="Logo" width="200">

- Fruit
  - Apple
  - Pear
- Bread

- [ ] Write
- [x] Test

1. Install it:

   ```bash
   pip install mdutils
   ```

2. Run `main.py`.
````

Loops, conditions and functions are plain Python. To reuse a part, write a function that creates its elements and call it
inside the `with`: its sections take their level from there.

## Common mistakes

- **An inline element alone in a `with` is lost.** `Link(...)` or `Image(...)` needs a `Paragraph` around it.
- **`Link` takes the text first**, then the URL. `Image` takes the alternative text first.
- **Strings are Markdown.** Use `Text(value)` for user input, file names and other data, so that `*`, `_` or `|` don't
  change the output.
- **Don't write heading levels or blank lines.** Nest a `Section`, and don't add `#` or `\n` to the text.
- **`", ".join(...)` needs strings:** `", ".join(str(Code(name)) for name in names)`.
- **An element has one place.** To repeat it, create it again, for example with a function.
- **There is no color or text size.** GitHub removes both.

## More

Read these only for what isn't here:

- [Each element, with its output](https://raw.githubusercontent.com/didix21/mdutils/master/doc/source/guide/elements.rst)
- [Reports from data, reusable components, your own elements](https://raw.githubusercontent.com/didix21/mdutils/master/doc/source/guide/advanced.rst)
- [Migrating from `MdUtils`, with examples of before and after](https://raw.githubusercontent.com/didix21/mdutils/master/doc/source/guide/migration.rst)
