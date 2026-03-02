"""
A module containing custom types including Pydantic validation
to be used inside the config fields.
"""
from typing import Annotated

from pydantic import AfterValidator, NonNegativeFloat, NonNegativeInt

from .validation import (validate_dir_path, validate_file_path,
                         validate_fraction, validate_uint8)

DirPath = Annotated[str, AfterValidator(validate_dir_path)]
FilePath = Annotated[str, AfterValidator(validate_file_path)]
Fraction = Annotated[NonNegativeFloat, AfterValidator(validate_fraction)]
Uint8 = Annotated[NonNegativeInt, AfterValidator(validate_uint8)]
