"""The only point of contact with the C generator of pycframe.

The signature of ``generate_header`` is provisional: a change in pycframe must
only affect this module.
"""

from collections.abc import Sequence

from pycframe.cgen import generate_header
from pycframe.types import StructType


def struct_header(protocol: str, messages: Sequence[StructType]) -> str:
    """Return the text of ``<protocol>_proto.h``.

    Raise ValueError if the names or the types cannot be turned into valid C.
    """
    return generate_header(protocol, messages)
