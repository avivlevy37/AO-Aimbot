"""
A module containing the different enum classes.
"""
from enum import StrEnum, auto


class EClass(StrEnum):
    """
    An enum class representing the supported classes that
    our fine-tuned model can recognize.
    """
    HUMANOID = auto()


class ECrosshair(StrEnum):
    """
    An enum class containing the Arcane Odyssey crosshairs that
    are supported for detection.
    """
    AIMED = 'aimed.png'
    NEUTRAL = 'neutral.png'


class EMode(StrEnum):
    """
    An enum class representing the different recognition modes.
    """
    AI = 'Artificial-Intelligence-augmented humanoid detection'
    CV = 'Computer-Vision-based auto-shoot helper'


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


class EWindowName(StrEnum):
    """
    An enum class representing different window names used throughout
    the program.
    """
    PROCESSED = 'Processed'
