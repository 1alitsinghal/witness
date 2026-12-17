"""Synthetic agent trials for Lalit Labs."""

__version__ = "0.2.0"

from .bench import benchmark
from .models import Model
from .trial import evaluate, verify

__all__ = ["Model", "benchmark", "evaluate", "verify"]
