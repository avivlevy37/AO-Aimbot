# pylint: disable=ungrouped-imports,wrong-import-position

from time import perf_counter

started = perf_counter()

import argparse
import logging
from dataclasses import dataclass
from pathlib import Path
from threading import Thread
from time import sleep
from typing import Any

import heartrate
import heartrate.files
import pyautogui as pg
from argcomplete import autocomplete
from colorama import Fore
from pygetwindow import Window

from screenshot_tools import Capture
from screenshot_tools.handles import WindowHandle

from .assistants import BaseAssistant, Clicker, Snapper
from .assistants.ai import try_load_model
from .config import parse_config
from .context import Context
from .enums import EMode
from .fps import print_fps
from .icon import create_icon
from .window import get_window, rel_to_window

WINDOW_NAME = "Roblox"


@dataclass
class Assistants:
    clicker: Clicker | None
    snapper: Snapper | None

    def __getitem__(self, item: EMode) -> BaseAssistant[Any]:
        modes = {
            EMode.AI: self.snapper,
            EMode.CV: self.clicker,
        }
        assistant = modes[item]
        if assistant is None:
            raise KeyError(item)
        return assistant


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
    window: Window,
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

        mouse_position = rel_to_window(pg.position(), window)
        model_screenshot = pg.screenshot(
            region=(
                window.left,
                window.top,
                window.width,
                window.height,
            ),
        )
        screenshot = next(capture)
        if screenshot is None:
            logging.warning("Empty frame received")
            continue
        context.fps += 1

        if not any(context.modes.values()):
            logging.info(
                "All detection modes are currently disabled. Waiting...",
            )
            context.events.mode_set.wait()
            context.events.mode_set.clear()  # Event handled
            continue

        if mouse_position is None:
            continue

        for mode, image in (
            (EMode.AI, model_screenshot),
            (EMode.CV, screenshot),
        ):
            if not context.modes[mode]:
                continue
            assistant = assistants[mode]
            assistant.assist(image, mouse_position)


def main() -> None:
    """The main function."""
    args = parse_args()
    logging.basicConfig(level=args.log_level)

    config = parse_config(args.config)
    model = try_load_model(config)
    context = Context(config, args.log_level)

    assert (window := get_window(WINDOW_NAME, verbose=True)) is not None
    assistants = Assistants(
        clicker=Clicker(context),
        snapper=(
            Snapper(context, model, window)
            if (is_ai_enabled := model is not None)
            else None
        ),
    )

    startup_duration = perf_counter() - started
    print(
        f"{Fore.GREEN}Ready! Took {startup_duration:.2f}s to initialize."
        + f"{Fore.RESET}",
    )
    icon = create_icon(context, is_ai_enabled)
    handle = try_get_handle(
        WINDOW_NAME,
        interval=config.runtime.window_sleep,
    )
    with Capture(handle) as capture:
        threads = [
            Thread(
                target=mainloop,
                kwargs={
                    "context": context,
                    "capture": capture,
                    "window": window,
                    "assistants": assistants,
                    "profile": args.profile or context.is_debug,
                },
                daemon=True,
            ),
            Thread(target=icon.run, daemon=True),
        ]
        if context.is_debug or args.print_fps:
            thread = Thread(target=print_fps, args=(context,), daemon=True)
            threads.append(thread)

        for thread in threads:
            thread.start()
        del thread

        context.events.stop.wait()
        del threads


if __name__ == "__main__":
    main()
