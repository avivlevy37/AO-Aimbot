from pydantic import BaseModel, NonNegativeFloat


class OverlayConfig(BaseModel):
    toggle_menu_key: str
    refresh_interval: NonNegativeFloat
    opacity: NonNegativeFloat
    click_haptic_duration: NonNegativeFloat
