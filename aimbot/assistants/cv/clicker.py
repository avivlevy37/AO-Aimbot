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

        template_config = context.config.runtime.cv.templating
        self.required_confidence: float = template_config.color_confidence
        cooldown_config = context.config.runtime.cv.cooldowns
        self.cooldown_config: CooldownConfig = cooldown_config

        self.ability_iterator = self._iter_abilities_inf(context)
        self.last_cast: dict[EAbility, float] = {}

    def cast(self, context: Context) -> None:
        # Cycle through all abilities but not indefinitely
        for _ in list(self._iter_abilities(context)):
            ability = next(self.ability_iterator)
            cooldown: float = getattr(self.cooldown_config, ability)
            now = perf_counter()
            if now - self.last_cast.get(ability, now) < cooldown:
                continue
            press(ability)
            self.last_cast[ability] = perf_counter()
            return

    def assist(
        self,
        context: Context,
        screenshot: MatLike,
        mouse: Point,
    ) -> None:
        crosshair: ECrosshair
        confidence: float

        if context.is_debug:
            identified = self.finder.identify_crosshair(screenshot, mouse)
            show_template_matches(
                context,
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
        self.cast(context)
