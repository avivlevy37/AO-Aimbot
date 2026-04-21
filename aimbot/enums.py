"""A module containing the different enum classes."""

from enum import IntEnum, StrEnum, auto


class EAbility(StrEnum):
    """An enum class with the different ability keys in Arcane
    Odyssey."""

    Q = auto()
    E = auto()
    R = auto()
    F = auto()
    Z = auto()
    X = auto()
    C = auto()
    V = auto()


class EAxis(IntEnum):
    """An enum class representing the indices of the different axes of
    OpenCV images."""

    Y = 0
    X = 1
    CHANNELS = 2
    COLOR = CHANNELS


class EChannelBGRA(IntEnum):
    """An enum class representing the indices of the different color
    channels of a BGRA pixel."""

    BLUE = 0
    GREEN = 1
    RED = 2
    ALPHA = 3


class EClass(StrEnum):
    """An enum class representing the supported classes that our fine-
    tuned model can recognize."""

    HUMANOID = auto()


class ECrosshair(StrEnum):
    """An enum class containing the Arcane Odyssey crosshairs that are
    supported for detection."""

    AIMED = "aimed.png"
    NEUTRAL = "neutral.png"


class EMode(StrEnum):
    """An enum class representing the different recognition modes."""

    AI = "Artificial-Intelligence-augmented humanoid detection"
    CV = "Computer-Vision-based auto-shoot helper"


class EWindowName(StrEnum):
    """An enum class representing different window names used throughout
    the program."""

    TEMPLATE_MATCHES = "Template Matches"
    MODEL_MATCHES = "Model Matches"
