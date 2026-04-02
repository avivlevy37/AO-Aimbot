"""
A module containing the logic of the 'Debug' section of the config.
"""

from pydantic import BaseModel, NonNegativeInt


class DebugConfig(BaseModel):
    """
    A model representing the 'Debug' section of the config.
    """

    is_debug: bool
    wait_key_milliseconds: NonNegativeInt
