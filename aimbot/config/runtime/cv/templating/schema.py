"""A module with the schema of the 'Runtime.CV.Templating' section of
the config."""

from pydantic import BaseModel

from ....types import Fraction


class TemplatingConfig(BaseModel):
    """A model representing the 'Runtime.CV.TemplateMatching' section of
    the config."""

    confidence: Fraction
    crosshair_asset_name: str
