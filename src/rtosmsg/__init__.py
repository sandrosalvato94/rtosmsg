"""C code generator for messages exchanged through FreeRTOS queues."""

from importlib.metadata import version

from rtosmsg.model import Protocol, Queue

__all__ = ["Protocol", "Queue"]
__version__ = version("rtosmsg")
