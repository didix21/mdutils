# Python
#
# This module implements the errors raised by mdutils.
#
# This file is part of mdutils. https://github.com/didix21/mdutils
#
# MIT License: (C) 2020 Dídac Coll

"""Errors raised by mdutils."""

__all__ = ["MdutilsError", "NestingError"]


class MdutilsError(Exception):
    """Base class of the errors raised by ``mdutils.elements``."""


class NestingError(MdutilsError, ValueError):
    """An element is in a place where it can't be, such as a section nested too deep."""
