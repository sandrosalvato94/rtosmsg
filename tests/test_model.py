from dataclasses import FrozenInstanceError

import pytest
from pycframe.types import EnumType, Field, StructType, bool8, u8, u16, u32

from rtosmsg import Protocol, Queue

MOTOR = StructType("motor", [Field("rpm", u32)])
STATUS = StructType("status", [Field("limit_reached", bool8)])
ALARM = StructType("alarm", [Field("code", u16)])


def numbered_messages(count):
    return [StructType(f"m{index}", [Field("value", u8)]) for index in range(count)]


def test_protocol_keeps_the_order_of_the_messages():
    assert Protocol("app", [STATUS, MOTOR]).messages == (STATUS, MOTOR)


def test_protocol_accepts_every_id_of_one_byte():
    assert len(Protocol("app", numbered_messages(256)).messages) == 256


@pytest.mark.parametrize(
    ("name", "messages", "error"),
    [
        ("my app", [MOTOR], "not a valid C identifier"),
        ("switch", [MOTOR], "not a valid C identifier"),
        ("pcf", [MOTOR], "reserved for the pycframe runtime"),
        ("PCF", [MOTOR], "reserved for the pycframe runtime"),
        ("app", [], "has no messages"),
        ("app", [MOTOR, MOTOR], "more than one message named 'motor'"),
        (
            "app",
            [MOTOR, StructType("Motor", [Field("rpm", u16)])],
            "more than one message named 'Motor'",
        ),
        ("app", numbered_messages(257), "has 257 messages, but the maximum is 256"),
        # Found by pycframe: the names are valid, but not together
        (
            "app",
            [
                StructType("a", [Field("mode", EnumType("mode", u8, {"IDLE": 0}))]),
                StructType("b", [Field("mode", EnumType("mode", u8, {"IDLE": 1}))]),
            ],
            "different enums named",
        ),
    ],
)
def test_protocol_rejects_bad_definitions(name, messages, error):
    with pytest.raises(ValueError, match=error):
        Protocol(name, messages)


def test_protocol_rejects_messages_of_the_wrong_type():
    with pytest.raises(TypeError, match="is not a StructType"):
        Protocol("app", [u8])


def test_protocol_rejects_a_name_of_the_wrong_type():
    with pytest.raises(TypeError, match="protocol name 5 is not a string"):
        Protocol(5, [MOTOR])


def test_protocol_is_immutable():
    source = [MOTOR]
    protocol = Protocol("app", source)
    source.append(STATUS)
    assert protocol.messages == (MOTOR,)
    with pytest.raises(FrozenInstanceError):
        protocol.name = "other"


def test_queue():
    queue = Queue("motor_task", [MOTOR, STATUS], depth=10, from_isr=[STATUS])
    assert queue.name == "motor_task"
    assert queue.messages == (MOTOR, STATUS)
    assert queue.depth == 10
    assert queue.from_isr == (STATUS,)


def test_queue_has_no_isr_messages_by_default():
    assert Queue("motor_task", [MOTOR], depth=1).from_isr == ()


def test_messages_with_enums_can_be_sent_from_an_isr():
    # Structs that contain an enum are not hashable in every Python version.
    mode = StructType("mode", [Field("value", EnumType("mode_id", u8, {"IDLE": 0}))])
    assert Queue("motor_task", [MOTOR, mode], depth=1, from_isr=[mode]).from_isr == (mode,)


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"name": "motor task"}, "not a valid C identifier"),
        ({"name": ""}, "not a valid C identifier"),
        ({"name": "velocità"}, "not a valid C identifier"),
        ({"messages": []}, "has no messages"),
        ({"messages": [MOTOR, MOTOR]}, "more than one message named 'motor'"),
        ({"depth": 0}, "depth must be at least 1"),
        ({"depth": -1}, "depth must be at least 1"),
        ({"from_isr": [ALARM]}, "'alarm' is in from_isr but not in the queue"),
        ({"from_isr": [STATUS, STATUS]}, "from_isr has more than one message named 'status'"),
        # Same name, different fields
        (
            {"from_isr": [StructType("status", [Field("other", u8)])]},
            "'status' is in from_isr but not in the queue",
        ),
    ],
)
def test_queue_rejects_bad_definitions(changes, error):
    arguments = {"name": "motor_task", "messages": [MOTOR, STATUS], "depth": 10} | changes
    with pytest.raises(ValueError, match=error):
        Queue(**arguments)


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"name": 5}, "queue name 5 is not a string"),
        ({"messages": ["motor"]}, "'motor' is not a StructType"),
        ({"depth": 2.0}, "is not an integer"),
        ({"depth": True}, "is not an integer"),
        ({"from_isr": ["status"]}, "from_isr: 'status' is not a StructType"),
    ],
)
def test_queue_rejects_arguments_of_the_wrong_type(changes, error):
    arguments = {"name": "motor_task", "messages": [MOTOR, STATUS], "depth": 10} | changes
    with pytest.raises(TypeError, match=error):
        Queue(**arguments)


def test_queue_depth_is_required():
    with pytest.raises(TypeError, match="depth"):
        Queue("motor_task", [MOTOR])


def test_queue_is_immutable():
    messages, from_isr = [MOTOR, STATUS], [STATUS]
    queue = Queue("motor_task", messages, depth=10, from_isr=from_isr)
    messages.clear()
    from_isr.clear()
    assert queue.messages == (MOTOR, STATUS)
    assert queue.from_isr == (STATUS,)
    with pytest.raises(FrozenInstanceError):
        queue.depth = 5
