"""
A module containing the schema of the 'Runtime' section of the config.
"""

from pydantic import BaseModel, NonNegativeFloat

from ..types import DirPath
from .ai import AIConfig
from .cv import CVConfig


class RuntimeConfig(BaseModel):
    """
    A model representing the 'Runtime' section of the config.
    """

    ai: AIConfig
    cv: CVConfig
    interval_sleep: NonNegativeFloat
    window_sleep: NonNegativeFloat
    asset_dir: DirPath
