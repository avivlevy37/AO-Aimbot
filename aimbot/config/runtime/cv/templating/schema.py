"""A module with the schema of the 'Runtime.CV.Templating' section of
the config."""

from pydantic import BaseModel

from ....types import Fraction


class TemplatingConfig(BaseModel):
    """A model representing the 'Runtime.CV.TemplateMatching' section of
    the config."""

    template_confidence: Fraction
    color_confidence: Fraction
    crosshair_asset_name: str
