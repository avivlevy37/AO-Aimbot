from pydantic import BaseModel, NonNegativeFloat

from .enums import EAbility

class CooldownConfig(BaseModel):
    q: NonNegativeFloat
    e: NonNegativeFloat
    r: NonNegativeFloat
    f: NonNegativeFloat
    z: NonNegativeFloat
    x: NonNegativeFloat
    c: NonNegativeFloat
    v: NonNegativeFloat


assert list(CooldownConfig.model_fields) == [
    str(ability).lower() for ability in EAbility
]
