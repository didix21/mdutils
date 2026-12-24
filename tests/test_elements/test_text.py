import pytest

pytest.importorskip("string.templatelib")

from string.templatelib import Interpolation, Template

from mdutils.elements import Bold, CodeBlock, Document, Paragraph


def test_paragraph_cleans_template_indentation_before_inserting_a_multiline_value():
    log = "line one\nline two"
    value = Template(
        "\n    Build failed.\n\n    ",
        Interpolation(log, "log", None, ""),
        "\n\n    See CI for details.\n",
    )
    with Document() as doc:
        Paragraph(value)
    assert str(doc) == "Build failed.\n\nline one\nline two\n\nSee CI for details."


def test_paragraph_template_renders_inline_elements():
    value = Template("Result: ", Interpolation(Bold("passed"), "result", None, ""), ".")
    with Document() as doc:
        Paragraph(value)
    assert str(doc) == "Result: **passed**."


def test_paragraph_template_formats_values_like_f_strings():
    value = Template(
        "Value: ",
        Interpolation(42, "number", None, ">5"),
        " / ",
        Interpolation("café", "text", "a", ""),
    )
    with Document() as doc:
        Paragraph(value)
    assert str(doc) == "Value:    42 / 'caf\\xe9'"


def test_paragraph_template_inside_parts_does_not_clean_again():
    value = Template("A ", Interpolation(Bold("b"), "value", None, ""), " C")
    with Document() as doc:
        Paragraph(value, " tail")
    assert str(doc) == "A **b** C tail"


def test_code_block_cleans_template_before_inserting_a_multiline_value():
    value = Template("\n    log = ", Interpolation("line one\nline two", "value", None, ""), "\n")
    with Document() as doc:
        CodeBlock(value, language="bash")
    assert str(doc) == "```bash\nlog = line one\nline two\n```"


def test_template_string_literal_syntax():
    source = '''
def render(log):
    with Document() as doc:
        Paragraph(t"""
            Build failed.

            {log}

            See CI for details.
        """)
    return str(doc)
'''
    namespace = {"Document": Document, "Paragraph": Paragraph}
    exec(source, namespace)
    assert namespace["render"]("line one\nline two") == "Build failed.\n\nline one\nline two\n\nSee CI for details."
