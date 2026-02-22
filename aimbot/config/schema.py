"""
A module containing the config schemas that include validation
logic within.
"""
from typing import Annotated

from pydantic import (AfterValidator, BaseModel, NonNegativeFloat,
                      NonNegativeInt)

from .validation import (validate_detection_classes, validate_dir_path,
                         validate_file_path)

DetectionClasses = Annotated[
    list[str],
    AfterValidator(validate_detection_classes),
]
DirPath = Annotated[str, AfterValidator(validate_dir_path)]
FilePath = Annotated[str, AfterValidator(validate_file_path)]


class RuntimeConfig(BaseModel):
    """
    A model representing the 'Runtime' section of the config.
    """
    interval_sleep: NonNegativeFloat
    window_sleep: NonNegativeFloat
    asset_dir: DirPath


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
