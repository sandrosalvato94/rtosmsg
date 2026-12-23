from pycframe.cgen import generate_header
from pycframe.types import (
    ArrayType,
    BitfieldType,
    Bits,
    EnumType,
    Field,
    StructType,
    VarArrayType,
    u8,
    u16,
)


def test_pycframe_types_are_available():
    mode = EnumType("mode", u8, {"IDLE": 0, "RUN": 1})
    flags = BitfieldType(u8, [Bits("ready", 1), Bits.reserved(7)])

    assert u16.c_type == "uint16_t"
    assert mode.c_type == "uint8_t"
    assert ArrayType(u16, 4).size == 8
    assert VarArrayType(u8, "length", 16).max_size == 16
    assert flags.shifts == (0, 1)


def test_pycframe_generates_structs():
    motor = StructType("motor", [Field("speed", u16)])

    assert "} app_motor_t;" in generate_header("app", [motor])
