"""Synthetic agent trials for Lalit Labs."""

__version__ = "0.4.0"

from .activity import case, evaluate_task, verify_task
from .bench import benchmark
from .models import Model
from .queue import Queue
from .trial import evaluate, verify

__all__ = [
    "Model",
    "Queue",
    "benchmark",
    "case",
    "evaluate",
    "evaluate_task",
    "verify",
    "verify_task",
]

