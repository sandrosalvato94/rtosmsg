"""Tests of the generated files, compared as text."""

from pathlib import Path

import pytest
from example import ALARM, APP, LOG_TASK, MOTOR, MOTOR_TASK, QUEUES, STATUS
from pycframe.types import EnumType, Field, StructType, u8

from rtosmsg import Protocol, Queue, generate
from rtosmsg.cgen import render

EXPECTED = Path(__file__).parent / "data" / "example"


def read_files(directory):
    return {path.name: path.read_bytes() for path in directory.iterdir()}


def test_example(tmp_path):
    generate(APP, QUEUES, output=tmp_path)
    assert read_files(tmp_path) == read_files(EXPECTED)


def test_default_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    generate(APP, QUEUES)
    assert read_files(tmp_path / "output") == read_files(EXPECTED)


def test_missing_directories_are_created(tmp_path):
    generate(APP, QUEUES, output=str(tmp_path / "rte" / "generated"))
    assert (tmp_path / "rte" / "generated" / "app_motor_task.c").is_file()


def test_only_changed_files_are_written(tmp_path):
    generate(APP, QUEUES, output=tmp_path)
    before = {path: path.stat().st_mtime_ns for path in tmp_path.iterdir()}

    deeper = Queue("log_task", LOG_TASK.messages, depth=21)
    # A read-only file cannot be written again without an error
    for path in before:
        if path.name != "app_log_task.c":
            path.chmod(0o444)
    generate(APP, [MOTOR_TASK, deeper], output=tmp_path)

    assert b"#define APP_LOG_TASK_DEPTH 21u" in (tmp_path / "app_log_task.c").read_bytes()
    for path, modified in before.items():
        path.chmod(0o666)
        if path.name != "app_log_task.c":
            assert path.stat().st_mtime_ns == modified


def test_nothing_is_written_if_the_description_is_wrong(tmp_path):
    foreign = Queue("other", [StructType("other", [Field("value", u8)])], depth=1)
    with pytest.raises(ValueError, match="not in protocol"):
        generate(APP, [MOTOR_TASK, foreign], output=tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_ids_are_the_same_in_every_queue():
    files = render(APP, QUEUES)
    line = "#define APP_MSG_STATUS ((uint8_t)1u)\n"
    assert line in files["app_motor_task.c"]
    assert line in files["app_log_task.c"]


def test_each_queue_sees_only_its_messages():
    files = render(APP, QUEUES)
    for name in ("app_motor_task.h", "app_motor_task_send.h", "app_motor_task.c"):
        assert "alarm" not in files[name].lower()


def test_isr_functions_are_generated_on_request():
    files = render(APP, QUEUES)
    assert "app_motor_task_send_status_from_isr(" in files["app_motor_task_send.h"]
    assert "app_motor_task_send_motor_from_isr(" not in files["app_motor_task_send.h"]
    assert "ISR" not in files["app_log_task.c"]
    assert "interrupt" not in files["app_log_task_send.h"]


def test_long_signatures_are_split():
    message = StructType("message_with_a_long_name", [Field("value", u8)])
    queue = Queue("queue_with_a_long_name", [message], depth=1, from_isr=[message])
    files = render(Protocol("firmware", [message]), [queue])
    expected = """\
BaseType_t firmware_queue_with_a_long_name_send_message_with_a_long_name(
    const firmware_message_with_a_long_name_t *msg,
    TickType_t wait);
"""
    assert expected in files["firmware_queue_with_a_long_name_send.h"]
    assert max(len(line) for text in files.values() for line in text.splitlines()) <= 100


def one_message(name, field="value", type_=u8):
    return StructType(name, [Field(field, type_)])


@pytest.mark.parametrize(
    ("messages", "queues", "error"),
    [
        ([MOTOR], [], "has no queues"),
        ([MOTOR], [("a", [MOTOR, STATUS])], "message 'status' is not in protocol 'app'"),
        ([MOTOR], [("a", [one_message("motor")])], "message 'motor' is not in protocol 'app'"),
        ([MOTOR], [("a", [MOTOR]), ("A", [MOTOR])], "queue 'a' and queue 'A' give the same C name"),
        # The queue would overwrite the files of the structs
        ([MOTOR], [("proto", [MOTOR])], "same C name APP_PROTO_H"),
        # app_a_send.h would belong to both queues
        ([MOTOR], [("a", [MOTOR]), ("a_send", [MOTOR])], "same C name APP_A_SEND_H"),
        ([MOTOR, one_message("h")], [("msg", [MOTOR])], "same C name APP_MSG_H"),
        (
            [one_message("mode", "value", EnumType("msg", u8, {"MODE": 5}))],
            [("a", ["mode"])],
            "same C name APP_MSG_MODE",
        ),
        ([one_message("mode", "APP_A_DEPTH")], [("a", ["mode"])], "same C name APP_A_DEPTH"),
    ],
)
def test_wrong_descriptions_are_rejected(messages, queues, error):
    protocol = Protocol("app", messages)
    by_name = {message.name: message for message in messages}
    queues = [
        Queue(name, [by_name.get(m, m) if isinstance(m, str) else m for m in contents], depth=1)
        for name, contents in queues
    ]
    with pytest.raises(ValueError, match=error):
        render(protocol, queues)


def test_message_names_that_differ_only_by_suffix_are_rejected():
    status, clash = one_message("status"), one_message("status_from_isr")
    queue = Queue("a", [status, clash], depth=1, from_isr=[status])
    with pytest.raises(ValueError, match="same C name app_a_send_status_from_isr"):
        render(Protocol("app", [status, clash]), [queue])


@pytest.mark.parametrize(
    ("protocol", "queues", "error"),
    [
        ("app", QUEUES, "'app' is not a Protocol"),
        (APP, ["motor_task"], "'motor_task' is not a Queue"),
        (APP, MOTOR_TASK, "queue 'motor_task' must be in a list"),
    ],
)
def test_arguments_of_the_wrong_type_are_rejected(protocol, queues, error):
    with pytest.raises(TypeError, match=error):
        render(protocol, queues)


def test_queues_can_come_from_an_iterator():
    assert render(APP, iter(QUEUES)) == render(APP, QUEUES)
    with pytest.raises(ValueError, match="has no queues"):
        render(APP, iter([]))


def test_unused_messages_are_allowed():
    files = render(Protocol("app", [MOTOR, ALARM]), [Queue("a", [ALARM], depth=1)])
    assert "#define APP_MSG_ALARM ((uint8_t)1u)" in files["app_a.c"]
