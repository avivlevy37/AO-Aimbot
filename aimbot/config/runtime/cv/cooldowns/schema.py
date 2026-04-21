from pydantic import BaseModel, NonNegativeFloat


class CooldownConfig(BaseModel):
    q: NonNegativeFloat
    e: NonNegativeFloat
    r: NonNegativeFloat
    f: NonNegativeFloat
    z: NonNegativeFloat
    x: NonNegativeFloat
    c: NonNegativeFloat
    v: NonNegativeFloat
