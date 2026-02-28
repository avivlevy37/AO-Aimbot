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

from screenshot_tools import screenshot_window

from .config import Config, parse_config
from .debug import show_model_matches
from .enums import EClass, EMode
from .icon import create_icon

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


def get_and_check_model(config: Config) -> YOLO | None:
    """
    Check the configuration and return a model--if appropriate.

    :param config: The module configurations.
    :return: A model object based on the requested model, or None if:
             1. AI Runtime is disabled.
             2. The model does not match the registered classes.
    """
    if not config.runtime_ai_config.is_enabled:
        return None
    model = YOLO(config.runtime_ai_config.model_path)
    class_names = list(model.names.values())
    valid_classes = [str(cls) for cls in EClass]
    if class_names != valid_classes:
        logging.warning(
            'Disabling AI: Model %s '
            'seems to support %s, '
            'but the registered classes are: %s',
            repr(Path(config.runtime_ai_config.model_path).name),
            class_names,
            valid_classes,
        )
        return None
    return model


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

    # Modes are not mutually exclusive
    model = get_and_check_model(config)
    modes: dict[EMode, bool] = {mode: False for mode in EMode}
    icon = create_icon(
        config=config,
        is_ai_enabled=model is not None, 
        mode_context=modes,
    )
    icon.run_detached()  # type: ignore

    stop = False
    while not stop:
        screenshot = screenshot_window(WINDOW_NAME)
        if screenshot is None:
            logging.warning("Couldn't locate window: %s", WINDOW_NAME)
            sleep(config.runtime.window_sleep)
            continue

        results: list[Results] | None = (  # type: ignore
            model(screenshot) if model is not None else None
        )
        if is_debug and show_model_matches(
                screenshot,
                results,
                config,
        ).should_close:
            stop = True
            continue


if __name__ == '__main__':
    main()
