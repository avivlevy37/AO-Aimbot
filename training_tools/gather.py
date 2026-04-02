"""
A script to take screenshots of the gameplay periodically.
"""
# PYTHON_ARGCOMPLETE_OK
import argparse
import logging
from datetime import datetime as DateTime
from pathlib import Path
from threading import Thread
from time import sleep

import cv2
from argcomplete import autocomplete
from cv2.typing import MatLike
from PIL import Image
from pystray import Icon  # type: ignore

from screenshot_tools.screenshots import screenshot_window

SCRIPT_DIR = Path(__file__).absolute().parent


def parse_args() -> argparse.Namespace:
    """
    Parses the arguments passed to the program execution.

    :return: The parsed arguments.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--interval-seconds',
        default=2,
        type=float,
    )
    parser.add_argument(
        '--window-name',
        '--window',
        default='Roblox',
    )
    parser.add_argument(
        '--output-dir',
        default=SCRIPT_DIR.parent / 'screenshots',
        type=Path,
    )
    autocomplete(parser)
    return parser.parse_args()


def save_screenshot(screenshot: MatLike, output_dir: Path) -> None:
    """
    A helper function that saves a screenshot into the destination
    directory.

    :param screenshot: The value of the screenshot.
    :param output_dir: Where to save the screenshot
                       (the name is derived).
    """
    name = DateTime.now().strftime('%Y%m%d@%H%M%S')
    image_path = output_dir / f'{name}.png'
    cv2.imwrite(image_path, screenshot)


def main() -> None:
    """
    The main function.
    """
    args = parse_args()
    output_dir: Path = args.output_dir
    if output_dir.exists():
        assert output_dir.is_dir(), (
            f'{output_dir} exists but is not a directory!'
        )
    else:
        output_dir.mkdir()

    icon = Icon(
        name=__file__,
        icon=Image.open(SCRIPT_DIR.parent / 'assets' / 'screenshot.ico'),
        title='Periodic Screenshots',
    )
    icon_thread = Thread(target=icon.run, daemon=True)  # type: ignore
    icon_thread.start()

    while True:
        screenshot = screenshot_window(args.window_name)
        if screenshot is None:
            logging.info('Waiting for %s...', repr(args.window_name))
            sleep(args.interval_seconds)
            continue
        thread = Thread(
            target=save_screenshot,
            args=(screenshot, output_dir),
        )
        thread.start()
        sleep(args.interval_seconds)


if __name__ == '__main__':
    main()
