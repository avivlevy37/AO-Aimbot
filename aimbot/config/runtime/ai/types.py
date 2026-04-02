"""
A module containing the custom types for the schema of the 'Runtime.AI'
section of the config.
"""

from typing import Annotated

from pydantic import AfterValidator

from .validation import validate_detection_classes

DetectionClasses = Annotated[
    list[str],
    AfterValidator(validate_detection_classes),
]
