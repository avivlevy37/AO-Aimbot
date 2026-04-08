"""A module containing the logic for handling the config file."""

import logging
from configparser import ConfigParser
from os import environ
from pathlib import Path

from ..enums import EClass
from .debug import DebugConfig
from .runtime import RuntimeConfig
from .runtime.ai import AIConfig
from .runtime.cv import CVConfig
from .runtime.cv.canny import CannyConfig
from .runtime.cv.templating import TemplatingConfig
from .schema import Config

SCRIPT_DIR = Path(__file__).parent
DEFAULT_CONFIG: dict[str, dict[str, object]] = {
    "Debug": {
        "IsDebug": False,
        "WaitKeyMilliseconds": 0,
    },
    "Runtime": {
        "IntervalInSeconds": 0,
        "SleepIfWindowNotFound": 2,
        "AssetDirectory": str(SCRIPT_DIR.parent.parent / "assets"),
        "IconAsset": "icon.png",
    },
    "Runtime.AI": {
        "IsEnabled": True,
        "ModelName": "yolov8n.pt",
        "DetectionClasses": ",".join([EClass.HUMANOID]),
    },
    "Runtime.CV.Canny": {
        "MinThreshold": 66,
        "MaxThreshold": 200,
    },
    "Runtime.CV.Templating": {
        "MinScale": 0.5,
        "MaxScale": 2.0,
        "ScalingSteps": 10,
        "ConfidenceThreshold": 0.6,
        "CrosshairAsset": "crosshair.png",
        "CannyMinThreshold": 66,
        "CannyMaxThreshold": 200,
    },
}
DEFAULT_CONFIG_PATH = Path("~/.ao-aimbot/config.ini").expanduser()


def parse_config(config_path: Path | None = None) -> Config:
    """
    Parse the aimbot's unique configuration INI files in the
    following ascending order of importance:
    1. Default config settings--defined above
    2. $HOME/.ao-aimbot/config.ini
    3. colon-separated .ini paths in the environment: AIMBOT_CONFIG_PATH
    4. <config_path>

    :param config_path: Path to a custom config path.
    :return: An object containing the validated config data.
    """
    parser = ConfigParser()
    parser.read_dict(DEFAULT_CONFIG)

    sources = [
        DEFAULT_CONFIG_PATH,
        *reversed(
            [
                Path(path)
                for path in environ.get("AIMBOT_CONFIG_PATH", "").split(":")
                if path
            ]
        ),
    ]
    parsed = parser.read(sources)
    if config_path is not None:
        assert config_path.is_file()
        assert parser.read(config_path)
    elif not parsed:
        logging.info(
            "Couldn't read any config file out of %s--resorting to default",
            [str(path) for path in sources],
        )

    return Config(
        debug=DebugConfig(
            is_debug=parser.getboolean("Debug", "IsDebug"),
            wait_key_milliseconds=parser.getint(
                "Debug",
                "WaitKeyMilliseconds",
            ),
        ),
        runtime=RuntimeConfig(
            ai=AIConfig(
                is_enabled=parser.getboolean("Runtime.AI", "IsEnabled"),
                model_name=parser.get("Runtime.AI", "ModelName"),
                detection_classes=parser.get(
                    "Runtime.AI",
                    "DetectionClasses",
                ).split(","),
            ),
            cv=CVConfig(
                canny=CannyConfig(
                    min_threshold=parser.getint(
                        "Runtime.CV.Canny",
                        "MinThreshold",
                    ),
                    max_threshold=parser.getint(
                        "Runtime.CV.Canny",
                        "MaxThreshold",
                    ),
                ),
                templating=TemplatingConfig(
                    min_scale=parser.getfloat(
                        "Runtime.CV.Templating",
                        "MinScale",
                    ),
                    max_scale=parser.getfloat(
                        "Runtime.CV.Templating",
                        "MaxScale",
                    ),
                    steps=parser.getint(
                        "Runtime.CV.Templating",
                        "ScalingSteps",
                    ),
                    confidence=parser.getfloat(
                        "Runtime.CV.Templating",
                        "ConfidenceThreshold",
                    ),
                    crosshair_asset_name=parser.get(
                        "Runtime.CV.Templating",
                        "CrosshairAsset",
                    ),
                ),
            ),
            interval_sleep=parser.getfloat("Runtime", "IntervalInSeconds"),
            window_sleep=parser.getfloat("Runtime", "SleepIfWindowNotFound"),
            asset_dir=parser.get("Runtime", "AssetDirectory"),
            icon_asset=parser.get("Runtime", "IconAsset"),
        ),
    )
