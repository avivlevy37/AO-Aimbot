"""
A module containing the logic for handling the config file.
"""
import logging
from configparser import ConfigParser
from pathlib import Path

from ..enums import EClass
from .schema import Config, DebugConfig, RuntimeAIConfig, RuntimeConfig

SCRIPT_DIR = Path(__file__).parent
DEFAULT_CONFIG: dict[str, dict[str, object]] = {
    'Runtime': {
        'IntervalInSeconds': 0,
        'SleepIfWindowNotFound': 2,
        'AssetDirectory': str(SCRIPT_DIR.parent.parent / 'assets'),
    },
    'Runtime.AI': {
        'IsEnabled': True,
        'ModelPath': Path('assets/yolov8n.pt'),
        'DetectionClasses': ','.join([EClass.HUMANOID]),
    },
    'Debug': {
        'IsDebug': False,
        'WaitKeyMilliseconds': 1,
    },
}
DEFAULT_CONFIG_PATH = Path('~/.ao-aimbot/config.ini').expanduser()


def parse_config(config_path: Path | None = None) -> Config:
    """
    Parse the aimbot's unique configuration INI file from:
    1. $HOME/.ao-aimbot/config.ini
    2. <config_path>
    3. <DEFAULT_CONFIG> -- defined above

    :param config_path: Path to a custom config path.
    :return: An object containing the validated config data.
    """
    if config_path is not None:
        assert config_path.is_file()

    parser = ConfigParser()
    parser.read_dict(DEFAULT_CONFIG)

    sources = [DEFAULT_CONFIG_PATH] + (
        [config_path] if config_path is not None else []
    )
    parsed = parser.read(sources)
    if not parsed:
        logging.info(
            "Couldn't read any config file out of %s--resorting to default",
            sources
        )

    return Config(
        runtime=RuntimeConfig(
            interval_sleep=parser.getfloat('Runtime', 'IntervalInSeconds'),
            window_sleep=parser.getfloat('Runtime', 'SleepIfWindowNotFound'),
            asset_dir=parser.get('Runtime', 'AssetDirectory'),
        ),
        runtime_ai_config=RuntimeAIConfig(
            is_enabled=parser.getboolean('Runtime.AI', 'IsEnabled'),
            model_path=parser.get('Runtime.AI', 'ModelPath'),
            detection_classes=parser.get(
                'Runtime.AI',
                'DetectionClasses',
            ).split(','),
        ),
        debug=DebugConfig(
            is_debug=parser.getboolean('Debug', 'IsDebug'),
            wait_key_milliseconds=parser.getint('Debug', 'WaitKeyMilliseconds'),
        ),
    )
