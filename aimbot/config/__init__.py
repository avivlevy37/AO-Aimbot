"""
This package includes logic for parsing configuration files.
"""

from .parsing import parse_config
from .schema import Config

__all__ = [
    "Config",
    "parse_config",
]
