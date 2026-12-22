"""The example of the RFC (https://github.com/didix21/mdutils/issues/159), compared with a saved document."""

from dataclasses import dataclass, field
from pathlib import Path

from mdutils.elements import (
    Alert,
    Bold,
    Code,
    CodeBlock,
    Details,
    Document,
    Italic,
    Link,
    Paragraph,
    Section,
    Table,
    TableOfContents,
    Text,
)

EXPECTED = Path(__file__).parent / "expected" / "report.md"


@dataclass
class Failure:
    test: str
    log: str


@dataclass
class Suite:
    name: str
    passed: int
    failures: list[Failure] = field(default_factory=list)


SUITES = [
    Suite("unit", 120, [Failure("test_*_slow", "  File 'a.py'\nAssertionError"), Failure("test_a|b", "```\nx\n```")]),
    Suite("integration", 32),
]


def status(failed):
    return Bold("✅ pass") if failed == 0 else Bold(f"❌ {failed} failed")


def failure_report(failure):
    Paragraph(f"{Bold('Test:')} {Text(failure.test)}")
    with Details("Log"):
        CodeBlock(failure.log, language="text")


def build():
    total = sum(len(suite.failures) for suite in SUITES)
    with Document(title="Nightly test report") as doc:
        Paragraph(f"Build {Code('a65cb8b')} on {Italic('master')} · {Link('CI run', 'https://ci.example/1')}")
        TableOfContents(depth=2)
        with Section("Summary"):
            Paragraph(f"""
                Overall result: {status(total)}.

                Plain strings are **Markdown**, so you can write it directly.
            """)
            Table(
                ["Suite", "Passed", "Failed", "Status"],
                [[s.name, s.passed, len(s.failures), status(len(s.failures))] for s in SUITES],
                align=["left", "right", "right", "center"],
            )
            if total:
                with Alert("warning"):
                    Paragraph(f"{total} tests failed.")
        with Section("Failures"):
            for suite in SUITES:
                if suite.failures:
                    with Section(suite.name):
                        for failure in suite.failures:
                            failure_report(failure)
        with Section("Appendix", toc=False):
            CodeBlock("pip install mdutils", language="bash")
    return doc


def test_the_example_gives_the_expected_document(tmp_path):
    path = tmp_path / "report.md"
    build().write(path)
    assert path.read_text(encoding="utf-8") == EXPECTED.read_text(encoding="utf-8")
