"""
A module containing logic to validate fields for the
'Runtime.AI' section of the config, as well as Pydantic annotated
types with validation.
"""

from typing import Annotated

from pydantic import AfterValidator

from ....enums import EClass


def validate_detection_classes(class_list: list[str]) -> list[str]:
    """
    Validate the comma-separated detection class to ensure they're
    all supported classes.

    :param class_list: A list of class names.
    :raise ValueError: If an element is not a valid EClass value.
    :return: The same value.
    """
    valid_classes = [str(cls) for cls in EClass]
    for cls in class_list:
        if cls not in valid_classes:
            raise ValueError(
                f'{cls!r} is not a valid class! Options are: {valid_classes}',
            )
    return class_list


DetectionClasses = Annotated[
    list[str],
    AfterValidator(validate_detection_classes),
]
