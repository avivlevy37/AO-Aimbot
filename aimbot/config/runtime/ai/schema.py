"""A module containing the schema of the 'Runtime.AI' section of the
config."""

from pydantic import BaseModel, NonNegativeFloat, NonNegativeInt

from .types import DetectionClasses


class AIConfig(BaseModel):
    """A model representing the 'Runtime.AI' section of the config."""

    is_enabled: bool
    model_name: str
    detection_classes: DetectionClasses
    max_auto_snap_distance: NonNegativeInt
    snap_drag_duration: NonNegativeFloat
