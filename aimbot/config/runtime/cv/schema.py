"""
A module with the schema of the 'Runtime.CV' section of the config.
"""

from pydantic import BaseModel

from .canny import CannyConfig
from .templating import TemplatingConfig


class CVConfig(BaseModel):
    """
    A model representing the 'Runtime.CV' section of the config.
    """

    canny: CannyConfig
    templating: TemplatingConfig
