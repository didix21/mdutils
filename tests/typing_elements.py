"""What type checkers accept and reject in mdutils.elements. mypy checks this file, and pytest doesn't run it.

A "type: ignore" that isn't needed is an error, so each one here is something that mypy must reject.
"""

from mdutils.elements import Align, Aligned, Table


def align() -> None:
    Aligned("center")
    Aligned(Align.CENTER)
    Aligned("centre")  # type: ignore[arg-type]
    Table(["a", "b"], align="center")
    Table(["a", "b"], align=Align.CENTER)
    Table(["a", "b"], align=["left", None])
    Table(["a", "b"], align=[Align.LEFT, "right"])
    Table(["a", "b"], align=[Align.LEFT, Align.RIGHT])
    Table(["a", "b"], align="centre")  # type: ignore[arg-type]
    Table(["a", "b"], align=["left", "centre"])  # type: ignore[list-item]
