# The MdUtils class

`MdUtils` is the only API of mdutils 1.x. It still works in 2.x, where new code should use `Document`.

## Use it

The examples on this page work in 1.x and 2.x. Each call adds to the end of the document:

```python
from mdutils import MdUtils

md = MdUtils(file_name="report", title="Report")
md.new_header(level=2, title="Summary")
md.new_paragraph("Result: **1 failed**.")
md.new_line()
md.new_table_array([["Suite", "Failed"], ["unit", "1"]], text_align="left")
md.new_list(["Fruit", ["Apple", "Pear"], "Bread"])
md.new_checkbox_list(["Write", "x Test"])
md.insert_code("pip install mdutils", language="bash")
md.new_paragraph("See " + md.new_inline_link(link="https://example.com", text="the log") + ".")
md.new_table_of_contents(table_title="Contents", depth=2)
text = md.get_md_text()
md.create_md_file()
```

- `create_md_file()` writes `report.md`: it adds the extension to `file_name`.
- `new_table_of_contents()` goes last, because it includes only the headers that exist. It is written at the start.
- Call `new_line()` before a table that follows a paragraph: some renderers need the blank line.
- Give the level of each header. The title is already a level 1 heading.
- `new_inline_link()` and `new_inline_image()` only return text: put it in a paragraph.
- Nothing is escaped. In a table, write `\|` for a `|` in a cell.
- Write `**bold**`, `*italics*` and `` `code` `` in the text. Don't use `bold_italics_code=`, `color=` or markers
  (`create_marker()`, `marker=`), which are deprecated in 2.x.

## Migrate to Document (2.x only)

Migrate only if the user wants to. It changes details of the output, such as the levels of the headings and the
indentation of lists, so compare the files before and after.

To go step by step, `md.add(element)` puts an element of `mdutils.elements` in an `MdUtils` document.

| `MdUtils` | `mdutils.elements` |
| --- | --- |
| `MdUtils(file_name, title)` | `with Document(title) as doc:` |
| `create_md_file()` | `doc.write("report.md")`, with the extension |
| `get_md_text()` | `str(doc)` |
| `new_header(level, title)` | `with Section(title):`, without a level |
| `new_table_of_contents(depth=...)` | `TableOfContents(depth)`, where you want it |
| `new_paragraph(text)`, `new_line(text)`, `write(text)` | `Paragraph(text)` |
| `bold_italics_code="b"`, `"i"`, `"c"` | `Bold`, `Italic`, `Code` |
| `align="center"` | `with Aligned("center"):` |
| `new_table(columns, rows, text)`, `new_table_array(data)` | `Table(header, rows)` |
| `new_list(items)` | `BulletList(items)` |
| `new_list(items, marked_with="1")` | `NumberedList(items)` |
| `new_checkbox_list(["x Test"])` | `TaskList([("Test", True)])` |
| `insert_code(code, language)` | `CodeBlock(code, language)` |
| `new_inline_link(link, text)` | `Link(text, url)`: the text goes first |
| `new_inline_image(text, path)` | `Image(alt, src)`, in a `Paragraph` |
| `Html.image(path, size, align)` | `Image(alt, src, width=...)`, in a `Paragraph` |
| `read_md_file(file_name)` | `Markdown(Path(file_name).read_text(encoding="utf-8"))` |
| Markers | Create a `Container()` where the text goes, and fill it later in a `with` |

There are more cases, with the output of each, in the
[migration guide](https://raw.githubusercontent.com/didix21/mdutils/master/doc/source/guide/migration.rst).
