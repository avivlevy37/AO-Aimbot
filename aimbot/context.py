"""A module containing the context used by the Aimbot program to
function."""

import logging
from dataclasses import dataclass, field
from threading import Event, Lock
from time import perf_counter

from .config import Config
from .enums import EAbility, EMode


class EventContext:
    def __init__(self) -> None:
        self.stop: Event = Event()
        self.mode_set: Event = Event()  # cleared by mainloop()


@dataclass
class OverlayState:
    is_menu_open: bool = False
    last_cast_ability: EAbility | None = None
    ability_to_cast: EAbility | None = None
    next_cast_ability: EAbility | None = None
    aim_feedback_until: float = 0.0
    cooldown_remaining: dict[EAbility, float] = field(
        default_factory=lambda: {
            ability: 0.0 for ability in EAbility
        },
    )

    def toggle_menu(self, lock: Lock) -> None:
        with lock:
            self.is_menu_open = not self.is_menu_open


class Context:
    """A class representing the data used by the Aimbot program to
    function."""

    # TODO: Make all attributes private! Access is via thread-safe methods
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

        self.lock = Lock()
        self.overlay = OverlayState()

    @property
    def is_debug(self) -> bool:
        """Check whether the program is run in debug mode."""
        return (
            logging.getLevelName(logging.DEBUG) == self.log_level
            or self.config.debug.is_debug
        )

    def toggle_mode(self, mode: EMode) -> None:
        with self.lock:
            self.modes[mode] = not self.modes[mode]
            if any(self.modes.values()):
                self.events.mode_set.set()

    def toggle_ability(self, ability: EAbility) -> None:
        with self.lock:
            is_enabled = self.enabled_abilities[ability]
            self.enabled_abilities[ability] = not is_enabled

    def set_aim_feedback(self, duration: float = 0.12) -> None:
        with self.lock:
            self.overlay.aim_feedback_until = perf_counter() + duration

    def is_aim_feedback_active(self) -> bool:
        with self.lock:
            return perf_counter() <= self.overlay.aim_feedback_until
