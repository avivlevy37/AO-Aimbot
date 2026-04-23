from time import perf_counter
from typing import Generator

from cv2.typing import MatLike
from pyautogui import Point
from pydirectinput import press

from ...config.runtime.cv.cooldowns import CooldownConfig
from ...context import Context
from ...crosshair_finder import CrosshairFinder
from ...debug import show_template_matches
from ...enums import EAbility, ECrosshair
from ..base import BaseAssistant


class Clicker(BaseAssistant):
    @staticmethod
    def _iter_abilities(
        context: Context,
        only_active: bool = True,
    ) -> Generator[EAbility, None, None]:
        for ability in EAbility:
            if only_active and not context.enabled_abilities[ability]:
                continue
            yield ability

    @classmethod
    def _iter_abilities_inf(
        cls,
        context: Context,
        only_active: bool = True,
    ) -> Generator[EAbility, None, None]:
        while True:
            yield from cls._iter_abilities(context, only_active)

    def __init__(self, context: Context) -> None:
        self.finder: CrosshairFinder = CrosshairFinder(context.config)

        self.context: Context = context

        template_config = context.config.runtime.cv.templating
        self.required_confidence: float = template_config.color_confidence
        cooldown_config = context.config.runtime.cv.cooldowns
        self.cooldown_config: CooldownConfig = cooldown_config

        self.ability_iterator = self._iter_abilities_inf(context)
        self.last_cast: dict[EAbility, float] = {}

    def get_cooldown(self, ability: EAbility) -> float:
        return getattr(self.cooldown_config, ability)

    def is_ready(self, ability: EAbility) -> bool:
        if ability not in self.last_cast:
            return True
        now = perf_counter()
        cooldown = self.get_cooldown(ability)
        return now - self.last_cast[ability] >= cooldown

    def cast(self) -> None:
        now = perf_counter()
        for ability in EAbility:
            cooldown = getattr(self.cooldown_config, ability)
            elapsed = now - self.last_cast.get(ability, now)
            remaining = max(0.0, cooldown - elapsed)
            # TODO: Change to cooldown UNTIL
            with self.context.lock:
                self.context.overlay.cooldown_remaining[ability] = remaining

        # Cycle through all abilities but not indefinitely
        active_abilities = list(self._iter_abilities(self.context))
        for _ in active_abilities:
            ability = self.context.overlay.ability_to_cast or next(self.ability_iterator)
            if self.is_ready(ability):
                continue
            press(ability)
            self.last_cast[ability] = perf_counter()

            # TODO: Way too long...
            with self.context.lock:
                self.context.overlay.last_cast_ability = ability
                self.context.overlay.ability_to_cast = self.context.overlay.next_cast_ability
                self.context.overlay.next_cast_ability = next(self.ability_iterator)
            return

    def assist(
        self,
        screenshot: MatLike,
        mouse: Point,
    ) -> None:
        crosshair: ECrosshair
        confidence: float

        if self.context.is_debug:
            identified = self.finder.identify_crosshair(screenshot, mouse)
            show_template_matches(
                self.context,
                screenshot,
                identified,
                mouse,
            )
            if identified is None:
                return
            crosshair, confidence = identified
        else:
            crosshair = ECrosshair.AIMED
            result = self.finder.find_crosshair(
                screenshot,
                crosshair,
                mouse,
            )
            if result is None:
                return
            confidence = result

        confident: bool = confidence >= self.required_confidence
        if crosshair != ECrosshair.AIMED or not confident:
            return
        self.context.set_aim_feedback()
        self.cast()
