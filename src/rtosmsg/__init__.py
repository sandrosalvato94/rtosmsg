"""C code generator for messages exchanged through FreeRTOS queues."""

from importlib.metadata import version

from rtosmsg.cgen import generate
from rtosmsg.model import Protocol, Queue

__all__ = ["Protocol", "Queue", "generate"]
__version__ = version("rtosmsg")
