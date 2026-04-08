"""A module containing the schema of the 'Runtime' section of the
config."""

from typing import Self
from pathlib import Path

from pydantic import BaseModel, NonNegativeFloat, model_validator

from ..types import DirPath
from .ai import AIConfig
from .cv import CVConfig


class RuntimeConfig(BaseModel):
    """A model representing the 'Runtime' section of the config."""

    ai: AIConfig
    cv: CVConfig
    interval_sleep: NonNegativeFloat
    window_sleep: NonNegativeFloat
    asset_dir: DirPath
    icon_asset: str

    @model_validator(mode="after")
    def _validate_assets(self) -> Self:
        asset_dir = Path(self.asset_dir)
        assert asset_dir.is_dir()

        crosshair = asset_dir / self.cv.templating.crosshair_asset_name
        assert crosshair.is_file()

        icon = asset_dir / self.icon_asset
        assert icon.is_file()

        return self
