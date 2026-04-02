"""
A module with the schema of the 'Runtime.CV.Canny' section
of the config.
"""

from pydantic import BaseModel, model_validator

from ....types import Uint8


class CannyConfig(BaseModel):
    """
    A model representing the 'Runtime.CV.Canny' section
    of the config.
    """

    min_threshold: Uint8
    max_threshold: Uint8

    @model_validator(mode="after")
    def validate_thresholds(self):
        """
        Ensure the Canny edge-detection thresholds are valid.

        :raises ValueError: If the minimum threshold is greater
                            than the maximum.
        :return: The config object itself.
        """
        if self.min_threshold > self.max_threshold:
            raise ValueError(
                f"The maximum Canny threshold ({self.max_threshold}) "
                f"must not be smaller than "
                f"the minimum ({self.min_threshold})!",
            )
        return self
