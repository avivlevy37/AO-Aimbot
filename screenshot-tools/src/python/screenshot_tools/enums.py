"""
A module containing the different enum classes.
"""

from enum import StrEnum, auto


class EWindowAttr(StrEnum):
    """
    An enum class that represents the window attributes that should
    be accessed to create the dimensions of a window for the sake of
    screenshots.
    """

    LEFT = auto()
    TOP = auto()
    WIDTH = auto()
    HEIGHT = auto()
