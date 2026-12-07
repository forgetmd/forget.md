"""Reference parser, validator and merger for FORGET.md (specification v0.1)."""

from .core import (
    Issue,
    Policy,
    parse,
    validate,
    load,
    merge,
    effective,
    DEFAULTS,
    SPEC_VERSION,
)

__all__ = [
    "Issue",
    "Policy",
    "parse",
    "validate",
    "load",
    "merge",
    "effective",
    "DEFAULTS",
    "SPEC_VERSION",
]
__version__ = "0.1.0"
