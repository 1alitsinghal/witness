"""Synthetic agent trials for Lalit Labs."""

__version__ = "0.2.0"

from .models import Model
from .trial import evaluate, verify
from .bench import benchmark

__all__ = ["Model", "evaluate", "verify", "benchmark"]
