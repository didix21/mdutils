# Python
#
# This module implements the alignment of tables and other elements.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""The alignment of tables and other elements."""

from typing import Literal

from mdutils.tools.TextUtils import Align

__all__ = ["Align", "Alignment", "read_alignment"]

Alignment = Literal["left", "center", "right"] | Align
"""What an ``align`` argument accepts."""


def read_alignment(align: Alignment, *, valid: str = "'left', 'center' or 'right'") -> str:
    """Return ``align`` as a plain lowercase string. ``valid`` are the values that the error names.

    Raises:
        ValueError: If ``align`` isn't an alignment.
    """
    # str.lower() also turns a member of Align into a plain string.
    name = str.lower(align)
    if name not in list(Align):
        raise ValueError(f"The alignment must be {valid}, not {align!r}")
    return name
