"""Synthetic agent trials for Lalit Labs."""

__version__ = "0.3.0"

from .bench import benchmark
from .models import Model
from .trial import evaluate, verify

from .activity import case, evaluate_task, verify_task
from .queue import Queue

__all__ = ["Model", "Queue", "benchmark", "case", "evaluate", "evaluate_task", "verify", "verify_task"]
