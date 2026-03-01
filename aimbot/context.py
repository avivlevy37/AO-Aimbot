"""
A module containing the context used by the Aimbot program to function.
"""
import logging
from typing import Annotated

from pydantic import AfterValidator, BaseModel

from .config import Config
from .enums import EMode


def _validate_log_level(level_name: str) -> str:
    """
    Ensure the level name is registered in the logging library.

    :param level_name: The level name to validate.
    :raises ValueError: If the level name is
                        not in logging.getLevelNamesMapping().
    :return: The same value.
    """
    valid_names = list(logging.getLevelNamesMapping())
    if not level_name in valid_names:
        raise ValueError(
            f'Invalid name {level_name!r}, '
            f'expected: {valid_names}',
        )
    return level_name


LogLevel = Annotated[str, AfterValidator(_validate_log_level)]


class Context(BaseModel):
    """
    A class representing the data used by the
    Aimbot program to function.
    """
    config: Config
    is_ai_enabled: bool
    modes: dict[EMode, bool]
    log_level: LogLevel
    should_close: bool = False

    @property
    def is_debug(self) -> bool:
        """
        Check whether the program is run in debug mode.
        """
        return (
            logging.getLevelName(logging.DEBUG) == self.log_level
            or self.config.debug.is_debug
        )
