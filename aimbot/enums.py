"""
A module containing the different enum classes.
"""
from enum import IntEnum, StrEnum, auto


class EMode(IntEnum):
    """
    An enum class representing the different recognition modes.
    """
    READY = auto()
    AI = auto()
    CV = auto()
    AUTO_SHOOT = auto()


class EWindowName(StrEnum):
    """
    An enum class representing different window names used throughout
    the program.
    """
    PROCESSED = 'Processed'
