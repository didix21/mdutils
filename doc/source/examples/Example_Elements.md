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

![Snow trees](../images/photo-of-snow-covered-trees.jpg)

### Size and alignment

```python
with Aligned("center"):
    Paragraph(Image("Sunset", SUNSET, width=300, height=200))
```

<div align="center">

<img src="../images/sunset.jpg" alt="Sunset" width="300" height="200">

</div>

## Quotes, alerts and details

```python
with Quote():
    Paragraph("Simple is better than complex.")
with Alert("tip"):
    Paragraph("GitHub shows alerts with a color and an icon.")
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
