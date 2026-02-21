"""
The entrypoint to this module.
"""
import argparse
import logging
from pathlib import Path
from time import sleep

from argcomplete import autocomplete
from ultralytics.engine.results import Results
from ultralytics.models import YOLO

from .config import parse_config
from .debug import show_model_matches
from .screenshot import screenshot_window

WINDOW_NAME = 'Roblox'


def parse_args() -> argparse.Namespace:
    """
    Parses the arguments passed to the program execution.
    
    :return: The parsed arguments.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--log-level',
        choices=logging.getLevelNamesMapping().keys(),
    )
    parser.add_argument(
        '--config',
        type=Path,
        help='An additional config file (alongside ~/.ao-aimbot/config.ini)',
    )
    autocomplete(parser)
    return parser.parse_args()


def main() -> None:
    """
    The main function.
    """
    args = parse_args()
    config = parse_config(args.config)
    is_debug: bool = (
        args.log_level == logging.getLevelName(logging.DEBUG)
        or config.debug.is_debug
    )
    model = YOLO(config.runtime_ai_config.model_path)

    stop = False
    while not stop:
        screenshot = screenshot_window(WINDOW_NAME)
        if screenshot is None:
            logging.warning("Couldn't locate window: %s", WINDOW_NAME)
            sleep(config.runtime.window_sleep)
            continue
        
        results: list[Results] = model(screenshot)  # type: ignore
        if is_debug and show_model_matches(
                screenshot,
                results,
                config,
        ).should_close:
            stop = True
            continue


if __name__ == '__main__':
    main()
