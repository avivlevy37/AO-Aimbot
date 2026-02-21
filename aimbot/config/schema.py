"""
A module containing the config schemas that include validation
logic within.
"""
from pathlib import Path
from typing import Annotated

from pydantic import (AfterValidator, BaseModel,  # type: ignore
                      NonNegativeFloat, NonNegativeInt)

from .validation import validate_detection_classes, validate_file_path

DetectionClasses = Annotated[
    list[str],
    AfterValidator(validate_detection_classes),
]
FilePath = Annotated[Path, AfterValidator(validate_file_path)]


class RuntimeConfig(BaseModel):
    """
    A model representing the 'Runtime' section of the config.
    """
    interval_sleep: NonNegativeFloat
    window_sleep: NonNegativeFloat


class RuntimeAIConfig(BaseModel):
    """
    A model representing the 'Runtime.AI' section of the config.
    """
    is_enabled: bool
    model_path: FilePath
    detection_classes: DetectionClasses


class DebugConfig(BaseModel):
    """
    A model representing the 'Debug' section of the config.
    """
    is_debug: bool
    wait_key_milliseconds: NonNegativeInt


class Config(BaseModel):
    """
    A model class representing the different sections of the config.
    """
    runtime: RuntimeConfig
    runtime_ai_config: RuntimeAIConfig
    debug: DebugConfig
