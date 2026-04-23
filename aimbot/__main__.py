# pylint: disable=ungrouped-imports,wrong-import-position

from time import perf_counter

started = perf_counter()

import argparse
import logging
from pathlib import Path
from threading import Thread
from time import sleep

import heartrate
import heartrate.files
import pyautogui as pg
from argcomplete import autocomplete
from colorama import Fore

from screenshot_tools import Capture
from screenshot_tools.handles import WindowHandle
from screenshot_tools.window import rel_to_window

from .assistants import BaseAssistant, Clicker, Snapper
from .assistants.ai import try_load_model
from .config import parse_config
from .context import Context
from .enums import EMode
from .fps import print_fps
from .icon import create_icon
from .overlay import OverlayManager

Assistants = dict[EMode, BaseAssistant]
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
    parser.add_argument(
        "--print-fps",
        action="store_true",
    )
    autocomplete(parser)
    return parser.parse_args()


def try_get_handle(
    window_name: str,
    retries: int | None = None,
    interval: float = 0.0,
) -> WindowHandle | None:
    i = 0
    while True:
        if retries is not None and i >= retries:
            return None

        try:
            return WindowHandle(window_name)
        except RuntimeError:
            pass

        logging.warning("Couldn't locate window: %s", window_name)
        i += 1
        sleep(interval)


def mainloop(
    context: Context,
    capture: Capture,
    assistants: Assistants,
    profile: bool = False,
) -> None:
    if profile:
        heartrate.trace(
            files=heartrate.files.all,
            browser=True,
            daemon=True,
        )

    is_first_run = True
    while True:
        sleep(0 if is_first_run else context.config.runtime.interval_sleep)
        is_first_run = False

        mouse_position = rel_to_window(pg.position(), WINDOW_NAME)
        screenshot = next(capture)
        if screenshot is None:
            logging.warning("Empty frame received")
            continue
        context.fps += 1

        if context.overlay.is_menu_open:
            continue

        if not any(context.modes.values()):
            logging.info(
                "All detection modes are currently disabled. Waiting...",
            )
            context.events.mode_set.wait()
            context.events.mode_set.clear()  # Event handled
            continue

        if mouse_position is None:
            continue

        for mode in EMode:
            if not context.modes[mode]:
                continue
            assistant = assistants[mode]
            assistant.assist(screenshot, mouse_position)


def main() -> None:
    """The main function."""
    args = parse_args()
    logging.basicConfig(level=args.log_level)

    config = parse_config(args.config)
    model = try_load_model(config)
    context = Context(config, args.log_level)

    assistants: Assistants = {EMode.CV: Clicker(context)}
    if is_ai_enabled := model is not None:
        assistants[EMode.AI] = Snapper(context, model)

    icon = create_icon(context, is_ai_enabled)
    overlay = OverlayManager(context)
    handle = try_get_handle(
        WINDOW_NAME,
        interval=config.runtime.window_sleep,
    )
    with Capture(handle) as capture:
        threads = [
            Thread(
                target=mainloop,
                args=(context, capture, assistants),
                kwargs={
                    "profile": args.profile or context.is_debug,
                },
                daemon=True,
            ),
            Thread(target=icon.run, daemon=True),
            Thread(target=overlay.run, daemon=True),
        ]
        if context.is_debug or args.print_fps:
            thread = Thread(target=print_fps, args=(context,), daemon=True)
            threads.append(thread)

        for thread in threads:
            thread.start()
        del thread

        startup_duration = perf_counter() - started
        print(
            f"{Fore.GREEN}Ready! Took {startup_duration:.2f}s to initialize."
            + f"{Fore.RESET}",
        )

        context.events.stop.wait()
        del threads


if __name__ == "__main__":
    main()
