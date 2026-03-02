"""
A module containing custom validation logic and functions.
"""
from pathlib import Path

import numpy as np
from pydantic import NonNegativeFloat, NonNegativeInt

from ..enums import EClass


def validate_file_path(file_path: str) -> str:
    """
    Validate a file path to ensure it exists as file.

    :param file_path: The path value to validate.
    :raises FileNotFoundError: If the path doesn't point to an existing
                               file.
    :return: The same value.
    """
    if not Path(file_path).is_file():
        raise FileNotFoundError(
            f"{file_path} doesn't seem to be a file!",
        )
    return file_path


def validate_dir_path(dir_path: str) -> str:
    """
    Validate a path to ensure it exists as directory.

    :param dir_path: The path value to validate.
    :raises FileNotFoundError: If the path doesn't point to an existing
                               directory.
    :return: The same value.
    """
    if not Path(dir_path).is_dir():
        raise FileNotFoundError(
            f"{dir_path} doesn't seem to be a directory!",
        )
    return dir_path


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


def validate_fraction(value: NonNegativeFloat) -> NonNegativeFloat:
    """
    Validate a floating point number to ensure it's
    beween 0-1 (exclusive).

    :param value: The number to check.
    :raises ValueError: If the number is out of bounds.
    :return: The same value.
    """
    if value >= 1:
        raise ValueError(f'Expected a fraction, got: {value}')
    return value


def validate_uint8(value: NonNegativeInt) -> NonNegativeInt:
    """
    Validate a numeric value to ensure it fits in a 
    C-style uint8_t variable.

    :param value: The numeric value to validate.
    :raises OverflowError: If the value is too big or small.
    :return: The same value.
    """
    _max = np.iinfo(np.uint8).max
    if not (0 <= value <= _max):
        raise OverflowError(
            f'Value can only be between 0-{_max}, got: {value}',
        )
    return value
