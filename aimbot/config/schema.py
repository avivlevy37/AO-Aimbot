"""
A module containing the config schemas that include validation
logic within.
"""

from pydantic import BaseModel

from .debug import DebugConfig
from .runtime import RuntimeConfig


class Config(BaseModel):
    """
    A model class representing the different sections of the config.
    """

    debug: DebugConfig
    runtime: RuntimeConfig
