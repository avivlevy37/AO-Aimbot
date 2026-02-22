"""
A module containing custom validation logic and functions.
"""
from pathlib import Path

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
