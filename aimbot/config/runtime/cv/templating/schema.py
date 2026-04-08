"""A module with the schema of the 'Runtime.CV.Templating' section of
the config."""

from typing import Self

from pydantic import BaseModel, PositiveFloat, PositiveInt, model_validator

from ....types import Fraction


class TemplatingConfig(BaseModel):
    """A model representing the 'Runtime.CV.TemplateMatching' section of
    the config."""

    min_scale: PositiveFloat
    max_scale: PositiveFloat
    steps: PositiveInt
    confidence: Fraction
    crosshair_asset_name: str

    @model_validator(mode="after")
    def validate_resizing(self) -> Self:
        """Validates the resizing configurations of the template-
        matching process.

        :raises ValueError: If the minimum greater than the maximum.
        :raises ValueError: Assert one step if scales are equal.
        :return: The config object itself.
        """
        if self.min_scale > self.max_scale:
            raise ValueError(
                f"The maximum scale ({self.max_scale}) must not "
                + f"be smaller than the minimum ({self.min_scale})!",
            )
        if self.min_scale == self.max_scale and self.steps != 1:
            raise ValueError(
                "With both scale bounds equal, there should be exactly "
                + "one step!",
            )
        return self
