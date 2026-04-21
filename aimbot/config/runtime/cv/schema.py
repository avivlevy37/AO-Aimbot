"""A module with the schema of the 'Runtime.CV' section of the
config."""

from pydantic import BaseModel

from .cooldowns import CooldownConfig
from .templating import TemplatingConfig


class CVConfig(BaseModel):
    """A model representing the 'Runtime.CV' section of the config."""

    cooldowns: CooldownConfig
    templating: TemplatingConfig
