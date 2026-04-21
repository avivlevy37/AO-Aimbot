"""A module containing the context used by the Aimbot program to
function."""

import logging
from threading import Event

from .config import Config
from .config.runtime.cv.cooldowns import EAbility
from .enums import EMode


class EventContext:
    def __init__(self) -> None:
        self.stop: Event = Event()
        self.mode_set: Event = Event()  # cleared by mainloop()


class Context:
    """A class representing the data used by the Aimbot program to
    function."""

    def __init__(self, config: Config, log_level: str) -> None:
        self.config = config

        self.modes: dict[EMode, bool] = {mode: False for mode in EMode}
        self.enabled_abilities: dict[EAbility, bool] = {
            ability: False for ability in EAbility
        }

        assert log_level in logging.getLevelNamesMapping(), log_level
        self.log_level = log_level

        self.events: EventContext = EventContext()
        self.fps: int = 0

    @property
    def is_debug(self) -> bool:
        """Check whether the program is run in debug mode."""
        return (
            logging.getLevelName(logging.DEBUG) == self.log_level
            or self.config.debug.is_debug
        )
