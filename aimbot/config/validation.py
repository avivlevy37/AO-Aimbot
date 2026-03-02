"""
A module containing custom validation logic and functions.
"""
from pathlib import Path

import numpy as np
from pydantic import NonNegativeFloat, NonNegativeInt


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
