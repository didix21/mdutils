# Python
#
# This module implements the table of mdutils.elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Tables."""

from collections.abc import Iterable

from mdutils._shared.escaping import table_cell
from mdutils.elements._values import check_value, render_value
from mdutils.elements.context import RenderContext
from mdutils.elements.core import Block

__all__ = ["Table"]

_DELIMITERS = {"left": ":---", "center": ":---:", "right": "---:"}


class Table(Block):
    """A table (GitHub Flavored Markdown).

    A cell is a Markdown string, an inline element or any other value. Column separators and line breaks in it are
    handled, except in deferred text. Rows with fewer cells than the header are filled with empty ones.

    Args:
        header: The titles of the columns.
        rows: The rows, each with its cells.
        align: ``"left"``, ``"center"`` or ``"right"`` for all the columns, or a list with one for each column, where
            None is the default of the renderer. The members of :class:`mdutils.Align` work too.

    Raises:
        ValueError: If the header is empty, a row has more cells than the header, or an alignment isn't valid.

    Example:
        >>> from mdutils.elements import Code, Document
        >>> with Document() as doc:
        ...     block = Table(["Suite", "Failed"], [["unit", 0], [Code("a|b"), 2]], align=["left", "right"])
        >>> print(doc)
        | Suite | Failed |
        | :--- | ---: |
        | unit | 0 |
        | `a\\|b` | 2 |
    """

    def __init__(
        self,
        header: Iterable[object],
        rows: Iterable[Iterable[object]] = (),
        *,
        align: str | Iterable[str | None] | None = None,
    ) -> None:
        self.header = _read_row(header)
        if not self.header:
            raise ValueError("A table needs at least one column")
        columns = len(self.header)
        self.rows = [_read_row(row) for row in rows]
        for number, row in enumerate(self.rows, 1):
            if len(row) > columns:
                raise ValueError(f"Row {number} has {len(row)} cells, but the table has {columns} columns")
        self.align = [align] * columns if align is None or isinstance(align, str) else list(align)
        if len(self.align) != columns:
            raise ValueError(f"There are {len(self.align)} alignments, but the table has {columns} columns")
        self._delimiters = [_delimiter(value) for value in self.align]

    def __repr__(self) -> str:
        return f"Table({self.header!r}, {self.rows!r}, align={self.align!r})"

    def render(self, ctx: RenderContext) -> str:
        lines = [self._row(self.header, ctx), _line(self._delimiters)]
        lines.extend(self._row(row, ctx) for row in self.rows)
        return "\n".join(lines)

    def _row(self, row: list[object], ctx: RenderContext) -> str:
        cells = [table_cell(render_value(cell, ctx)) for cell in row]
        return _line(cells + [""] * (len(self.header) - len(cells)))


def _read_row(row: Iterable[object]) -> list[object]:
    if isinstance(row, str):
        raise TypeError("A row must be a list of cells, not a string")
    cells = list(row)
    for cell in cells:
        check_value(cell)
    return cells


def _delimiter(align: str | None) -> str:
    if align is None:
        return "---"
    # str.lower() also turns a member of Align into a plain string.
    delimiter = _DELIMITERS.get(str.lower(align))
    if delimiter is None:
        raise ValueError(f"The alignment must be 'left', 'center', 'right' or None, not {align!r}")
    return delimiter


def _line(cells: list[str]) -> str:
    return f"| {' | '.join(cells)} |"
