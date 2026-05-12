import logging
from pathlib import Path

from ultralytics.models import YOLO

from ...config import Config
from ...enums import EClass


def try_load_model(config: Config) -> YOLO | None:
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

    class_names = set(model.names.values())
    valid_classes = {str(cls) for cls in EClass}
    if not valid_classes <= class_names:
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
