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
from .runtime.cv.cooldowns import CooldownConfig
from .runtime.cv.templating import TemplatingConfig
from .runtime.overlay import OverlayConfig
from .schema import Config

SCRIPT_DIR = Path(__file__).parent
DEFAULT_CONFIG: dict[str, dict[str, object]] = {
    "Debug": {
        "IsDebug": False,
        "WaitKeyMilliseconds": 1,
    },
    "Runtime": {
        "IntervalInSeconds": 0.0,
        "SleepIfWindowNotFound": 2.0,
        "AssetDirectory": str(SCRIPT_DIR.parent.parent / "assets"),
        "IconAsset": "icon.png",
    },
    "Runtime.AI": {
        "IsEnabled": True,
        "ModelName": "yolov8n.pt",
        "DetectionClasses": ",".join([EClass.HUMANOID]),
    },
    "Runtime.Overlay": {
        "ToggleMenuKey": "f10",
        "RefreshIntervalInSeconds": 0.05,
        "Opacity": 0.9,
        "ClickHapticDuration": 1.2,
    },
    "Runtime.CV.ClickCooldowns": {
        "Q": 0.0,
        "E": 0.0,
        "R": 0.0,
        "F": 0.0,
        "Z": 0.0,
        "X": 0.0,
        "C": 0.0,
        "V": 0.0,
    },
    "Runtime.CV.Templating": {
        "TemplateConfidenceThreshold": 0.6,
        "ColorConfidenceThreshold": 0.9,
        "CrosshairAsset": "crosshair.png",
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

    path_entries = environ.get("AIMBOT_CONFIG_PATH", "").split(":")
    sources = [DEFAULT_CONFIG_PATH] + [
        Path(path) for path in path_entries if path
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
                cooldowns=CooldownConfig(
                    q=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "Q",
                    ),
                    e=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "E",
                    ),
                    r=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "R",
                    ),
                    f=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "F",
                    ),
                    z=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "Z",
                    ),
                    x=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "X",
                    ),
                    c=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "C",
                    ),
                    v=parser.getfloat(
                        "Runtime.CV.ClickCooldowns",
                        "V",
                    ),
                ),
                templating=TemplatingConfig(
                    template_confidence=parser.getfloat(
                        "Runtime.CV.Templating",
                        "TemplateConfidenceThreshold",
                    ),
                    color_confidence=parser.getfloat(
                        "Runtime.CV.Templating",
                        "ColorConfidenceThreshold",
                    ),
                    crosshair_asset_name=parser.get(
                        "Runtime.CV.Templating",
                        "CrosshairAsset",
                    ),
                ),
            ),
            interval_sleep=parser.getfloat(
                "Runtime",
                "IntervalInSeconds",
            ),
            overlay=OverlayConfig(
                toggle_menu_key=parser.get(
                    "Runtime.Overlay",
                    "ToggleMenuKey",
                ),
                refresh_interval=parser.getfloat(
                    "Runtime.Overlay",
                    "RefreshIntervalInSeconds",
                ),
                opacity=parser.getfloat(
                    "Runtime.Overlay",
                    "Opacity",
                ),
                click_haptic_duration=parser.getfloat(
                    "Runtime.Overlay",
                    "ClickHapticDuration",
                ),
            ),
            window_sleep=parser.getfloat(
                "Runtime",
                "SleepIfWindowNotFound",
            ),
            asset_dir=parser.get("Runtime", "AssetDirectory"),
            icon_asset=parser.get("Runtime", "IconAsset"),
        ),
    )
