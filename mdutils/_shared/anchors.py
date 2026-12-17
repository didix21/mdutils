# Python
#
# This module builds header anchors the same way GitHub does.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2018 Dídac Coll
import unicodedata
from typing import Dict, Optional

# Unicode general categories that are kept in an anchor: letters, marks, decimal and letter numbers, and
# connector punctuation such as ``_``. Everything else is removed, except a space (turned into ``-``) and ``-``.
_KEPT_CATEGORIES = ("Lu", "Ll", "Lt", "Lm", "Lo", "Mn", "Mc", "Me", "Nd", "Nl", "Pc")

# Symbols that Unicode also marks as alphabetic (circled and squared Latin letters). GitHub keeps them.
_ALPHABETIC_SYMBOLS = (
    (0x24B6, 0x24E9),
    (0x1F130, 0x1F149),
    (0x1F150, 0x1F169),
    (0x1F170, 0x1F189),
)


def _is_kept(character: str) -> bool:
    if character in (" ", "-") or unicodedata.category(character) in _KEPT_CATEGORIES:
        return True
    code_point = ord(character)
    return any(first <= code_point <= last for first, last in _ALPHABETIC_SYMBOLS)


def slugify(title: str, occurrences: Optional[Dict[str, int]] = None) -> str:
    """Return the anchor that GitHub generates for a header title.

    The title is lowercased, punctuation and symbols are removed (Unicode letters, digits, ``_`` and ``-`` are
    kept) and every space becomes ``-``.

    Args:
        title: The header title.
        occurrences: Anchors already used in the same document. When given, a repeated anchor gets ``-1``,
            ``-2``, ... appended, like GitHub does for duplicate headers, and the dictionary is updated.

    Returns:
        The anchor, without the leading ``#``.

    Example:
        >>> slugify("Café & Crème!")
        'café--crème'
        >>> seen = {}
        >>> [slugify("Intro", seen), slugify("Intro", seen)]
        ['intro', 'intro-1']
    """
    anchor = "".join(c for c in title.lower() if _is_kept(c)).replace(" ", "-")
    if occurrences is None:
        return anchor

    unique_anchor = anchor
    while unique_anchor in occurrences:
        occurrences[anchor] += 1
        unique_anchor = f"{anchor}-{occurrences[anchor]}"
    occurrences[unique_anchor] = 0
    return unique_anchor
