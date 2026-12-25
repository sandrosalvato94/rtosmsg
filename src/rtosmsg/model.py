"""Description of the messages and of the queues that carry them."""

from collections.abc import Sequence
from dataclasses import KW_ONLY, dataclass

from pycframe.types import StructType

from rtosmsg.structs import struct_header

# Message IDs are stored in a uint8_t.
MAX_MESSAGES = 256

# Prefix of the pycframe runtime: a struct named "status" would give pcf_status_t.
_RESERVED_PROTOCOL = "pcf"


def _checked_messages(messages: Sequence[StructType], owner: str) -> tuple[StructType, ...]:
    """Return a read-only copy of a list of messages without repetitions."""
    checked = tuple(messages)
    names = set()
    for message in checked:
        if not isinstance(message, StructType):
            raise TypeError(f"{owner}: {message!r} is not a StructType")
        # C names are built in one case, so names must differ by more than case.
        if message.name.lower() in names:
            raise ValueError(f"{owner} has more than one message named {message.name!r}")
        names.add(message.name.lower())
    return checked


@dataclass(frozen=True)
class Protocol:
    """The messages of a firmware.

    The position of a message in ``messages`` gives its ID, which is the same in
    every queue.
    """

    name: str
    messages: Sequence[StructType]

    def __post_init__(self) -> None:
        if not isinstance(self.name, str):
            raise TypeError(f"protocol name {self.name!r} is not a string")
        owner = f"protocol {self.name!r}"
        object.__setattr__(self, "messages", _checked_messages(self.messages, owner))
        if not self.messages:
            raise ValueError(f"{owner} has no messages")
        if len(self.messages) > MAX_MESSAGES:
            raise ValueError(
                f"{owner} has {len(self.messages)} messages, but the maximum is {MAX_MESSAGES}"
            )
        # Checks every C name that comes from the protocol and from its structs.
        struct_header(self.name, self.messages)
        if self.name.lower() == _RESERVED_PROTOCOL:
            raise ValueError(f"{owner}: the name is reserved for the pycframe runtime")


@dataclass(frozen=True)
class Queue:
    """The queue of one receiving task.

    ``depth`` is the number of messages the queue can hold. Messages listed in
    ``from_isr`` can also be sent from an interrupt.
    """

    name: str
    messages: Sequence[StructType]
    _: KW_ONLY
    depth: int
    from_isr: Sequence[StructType] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.name, str):
            raise TypeError(f"queue name {self.name!r} is not a string")
        owner = f"queue {self.name!r}"
        # C keywords are allowed: the name is always preceded by the protocol.
        if not (self.name.isascii() and self.name.isidentifier()):
            raise ValueError(f"{owner}: the name is not a valid C identifier")
        if not isinstance(self.depth, int) or isinstance(self.depth, bool):
            raise TypeError(f"{owner}: depth {self.depth!r} is not an integer")
        if self.depth < 1:
            raise ValueError(f"{owner}: depth must be at least 1, not {self.depth}")

        messages = _checked_messages(self.messages, owner)
        if not messages:
            raise ValueError(f"{owner} has no messages")
        from_isr = _checked_messages(self.from_isr, f"{owner}: from_isr")
        for message in from_isr:
            if message not in messages:
                raise ValueError(
                    f"{owner}: message {message.name!r} is in from_isr but not in the queue"
                )
        object.__setattr__(self, "messages", messages)
        object.__setattr__(self, "from_isr", from_isr)
