"""The entrypoint to this module."""

import argparse
import logging
from pathlib import Path
from threading import Thread
from time import sleep

import heartrate
import heartrate.files
from argcomplete import autocomplete
from pydirectinput import press
from ultralytics.engine.results import Results
from ultralytics.models import YOLO

from enums import ECrosshair
from screenshot_tools import Capture
from screenshot_tools.handles import WindowHandle

from . import debug
from .config import Config, parse_config
from .context import Context
from .crosshair_finder import CrosshairFinder
from .enums import EClass, EMode
from .icon import create_icon

WINDOW_NAME = "Roblox"


def parse_args() -> argparse.Namespace:
    """Parses the arguments passed to the program execution.

    :return: The parsed arguments.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--log-level",
        choices=logging.getLevelNamesMapping().keys(),
        default=logging.getLevelName(logging.WARNING),
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="An additional config file (alongside ~/.ao-aimbot/config.ini)",
    )
    parser.add_argument(
        "--profile",
        action="store_true",
    )
    autocomplete(parser)
    return parser.parse_args()


def get_and_check_model(config: Config) -> YOLO | None:
    """Check the configuration and return a model--if appropriate.

    :param config: The module configurations.
    :return: A model object based on the requested model, or None if:
             1. AI Runtime is disabled.
             2. The model does not match the registered classes.
    """
    if not config.runtime.ai.is_enabled:
        return None
    asset_dir = Path(config.runtime.asset_dir)
    model_name = config.runtime.ai.model_name
    model = YOLO(asset_dir / model_name)

    class_names = list(model.names.values())
    valid_classes = [str(cls) for cls in EClass]
    if class_names != valid_classes:
        logging.warning(
            "Disabling AI: Model %s "
            "seems to support %s, "
            "but the registered classes are: %s",
            repr(model_name),
            class_names,
            valid_classes,
        )
        return None
    return model


def main() -> None:
    """The main function."""
    args = parse_args()
    logging.basicConfig(level=args.log_level)
    config = parse_config(args.config)

    model = get_and_check_model(config)
    finder = CrosshairFinder(config)
    context = Context(
        config=config,
        is_ai_enabled=model is not None,
        modes={mode: False for mode in EMode},
        log_level=args.log_level,
    )

    if args.profile or context.is_debug:
        heartrate.trace(
            heartrate.files.all,
            browser=True,
            daemon=True,
        )

    icon = create_icon(context)
    icon_thread = Thread(target=icon.run, daemon=True)
    icon_thread.start()

    while True:
        try:
            handle = WindowHandle("Roblox")
            break
        except RuntimeError:
            logging.warning("Couldn't locate window: %s", WINDOW_NAME)
            sleep(config.runtime.window_sleep)

    fps = 0

    def _print_fps() -> None:
        nonlocal context, fps
        while True:
            sleep(1)
            if any(context.modes.values()):
                logging.debug("FPS: %d", fps)
            fps = 0

    fps_thread = Thread(target=_print_fps, daemon=True)
    fps_thread.start()

    with Capture(handle) as capture:
        should_sleep = False
        while not context.should_close:
            if should_sleep:
                sleep(config.runtime.interval_sleep)
            else:
                should_sleep = True

            screenshot = next(capture)
            if screenshot is None:
                logging.warning("Empty frame received")
                continue
            fps += 1

            printed_waiting = False
            while not any(context.modes.values()) and not context.should_close:
                if not printed_waiting:
                    logging.info(
                        "All detection modes are currently disabled. "
                        + "Waiting...",
                    )
                    printed_waiting = True
                sleep(config.runtime.interval_sleep)

            if context.should_close:
                continue

            if context.modes[EMode.AI]:
                results: list[Results] | None = (
                    model(screenshot) if model is not None else None
                )
                debug.show_model_matches(context, screenshot, results)
                if context.should_close:
                    continue

            if context.modes[EMode.CV]:
                if context.is_debug:
                    identified = finder.identify_crosshair(screenshot)
                    debug.show_template_matches(
                        context,
                        screenshot,
                        identified,
                    )
                    if identified is None or context.should_close:
                        continue
                    crosshair, result = identified
                else:
                    crosshair = ECrosshair.AIMED
                    result = finder.find_crosshair(screenshot, crosshair)
                    if result is None:
                        continue

                if crosshair != ECrosshair.AIMED or result.confidence < 0.94:
                    continue
                press("q")


if __name__ == "__main__":
    main()
