import pytest

from mdutils.elements import Bold, Document, Paragraph, Section
from mdutils.errors import NestingError


def test_empty_documents():
    assert str(Document()) == ""
    assert str(Document(title="T")) == "# T"


def test_rendering_twice_and_after_a_change():
    with Document(title="T") as doc:
        Paragraph("a")
    assert str(doc) == doc.render() == "# T\n\na"
    doc.add(Paragraph("b"))
    assert str(doc) == "# T\n\na\n\nb"


def test_there_is_exactly_one_blank_line_between_blocks():
    with Document() as doc:
        Paragraph("\n\na\n\n")
        Paragraph("")
        Paragraph()
        with Section("s"):
            pass
        Paragraph("b")
    assert str(doc) == "a\n\n# s\n\nb"


def test_paragraph_removes_the_indentation_of_a_single_string():
    with Document() as doc:
        Paragraph("""
            One
              two
        """)
    assert str(doc) == "One\n  two"


def test_paragraph_parts_keep_their_spaces():
    with Document() as doc:
        Paragraph("a ", Bold("b"), " c")
        Paragraph(f"a {Bold('b')} c")
    assert str(doc) == "a **b** c\n\na **b** c"


@pytest.mark.parametrize("title", ["C #", "C ##", "#", "C#"])
def test_heading_keeps_final_hashes(title, to_html):
    with Document() as doc:
        Section(title)
    assert to_html(str(doc)) == f"<h1>{title}</h1>"


def test_a_heading_is_one_line():
    with Document() as doc:
        Section("a\n  b\r\nc")
        Section(Bold("d"))
    assert str(doc) == "# a b c\n\n# **d**"


def nested(depth):
    if depth:
        with Section(f"s{depth}"):
            nested(depth - 1)


def test_sections_nest_up_to_level_six():
    with Document(title="T") as doc:
        nested(5)
    assert str(doc).endswith("###### s1")
    with Document(title="T") as doc:
        nested(6)
    with pytest.raises(NestingError, match="6 heading levels"):
        str(doc)


def test_write(tmp_path):
    path = tmp_path / "report.md"
    with Document(title="Café") as doc:
        Paragraph("✅\nb")
    doc.write(path)
    assert path.read_bytes() == "# Café\n\n✅\nb\n".encode()
    doc.write(str(path))
    assert path.read_bytes() == "# Café\n\n✅\nb\n".encode()


def test_a_rendering_error_keeps_the_existing_file(tmp_path):
    path = tmp_path / "report.md"
    path.write_text("old")
    with Document() as doc:
        nested(7)
    with pytest.raises(NestingError):
        doc.write(path)
    assert path.read_text() == "old"
