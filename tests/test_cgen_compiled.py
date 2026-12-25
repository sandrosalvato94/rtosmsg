"""Tests of the generated code, checked by a C compiler.

No executable is created: antivirus programs often stop new unsigned ones. The
behaviour of the code is not tested here.
"""

import shutil
import subprocess
from pathlib import Path

import pytest
from example import APP, QUEUES
from pycframe.types import ArrayType, Field, StructType, u8

from rtosmsg import Protocol, Queue, generate

COMPILER = next(filter(None, map(shutil.which, ("gcc", "clang"))), None)
FREERTOS = Path(__file__).parent / "freertos"
FLAGS = [
    "-std=c99",
    "-Wall",
    "-Wextra",
    "-Wpedantic",
    "-Wconversion",
    "-Wshadow",
    "-Wstrict-prototypes",
    "-Wmissing-prototypes",
    "-Werror",
    "-fsyntax-only",
]

CXX_COMPILER = next(filter(None, map(shutil.which, ("g++", "clang++"))), None)
CXX_FLAGS = ["-std=c++11", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-fsyntax-only"]

pytestmark = pytest.mark.skipif(COMPILER is None, reason="no C compiler (gcc or clang) on the PATH")
needs_cxx = pytest.mark.skipif(
    CXX_COMPILER is None, reason="no C++ compiler (g++ or clang++) on the PATH"
)


def compile_c(directory, source, *options):
    command = [COMPILER, *FLAGS, *options, "-I", str(FREERTOS), "-I", ".", source]
    return subprocess.run(command, cwd=directory, capture_output=True, text=True, check=False)


@pytest.fixture
def example(tmp_path):
    generate(APP, QUEUES, output=tmp_path)
    return tmp_path


def compile_user_code(directory, code):
    (directory / "user.c").write_text(code, encoding="utf-8")
    return compile_c(directory, "user.c")


@pytest.mark.parametrize("source", ["app_motor_task.c", "app_log_task.c"])
def test_sources_compile(example, source):
    result = compile_c(example, source)
    assert result.returncode == 0, result.stderr


def test_every_header_can_be_included_alone_and_twice(example):
    headers = sorted(path.name for path in example.glob("*.h"))
    assert len(headers) == 5
    for header in headers:
        result = compile_user_code(example, f'#include "{header}"\n' * 2 + "extern int unused;\n")
        assert result.returncode == 0, result.stderr


def test_message_names_can_become_c_keywords(tmp_path):
    messages = [StructType(name, [Field("value", u8)]) for name in ("Int", "bool", "Switch")]
    queue = Queue("Default", messages, depth=1, from_isr=messages)
    generate(Protocol("app", messages), [queue], output=tmp_path)
    result = compile_c(tmp_path, "app_default.c")
    assert result.returncode == 0, result.stderr


def test_static_allocation_is_required(example):
    result = compile_c(example, "app_motor_task.c", "-DconfigSUPPORT_STATIC_ALLOCATION=0")
    assert result.returncode != 0
    assert "configSUPPORT_STATIC_ALLOCATION must be 1" in result.stderr


@pytest.mark.parametrize(
    ("depth", "length", "error"),
    [(255, 254, None), (256, 1, "depth_fits"), (1, 255, "element_fits")],
    ids=["largest", "depth", "element"],
)
def test_depth_and_element_size_must_fit_in_ubasetype(tmp_path, depth, length, error):
    # With the ID, an element is one byte larger than the message.
    message = StructType("m", [Field("data", ArrayType(u8, length))])
    generate(Protocol("app", [message]), [Queue("a", [message], depth=depth)], output=tmp_path)
    result = compile_c(tmp_path, "app_a.c", "-DTEST_UBASE_TYPE=unsigned char")
    if error is None:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode != 0
        # GCC and Clang word the error differently
        assert error in result.stderr
        assert "negative" in result.stderr


RECEIVER = """\
#include "app_motor_task.h"

void motor_task(void *argument);

void app_motor_task_on_motor(const app_motor_t *msg) { (void)msg->rpm; }
void app_motor_task_on_status(const app_status_t *msg) { (void)msg->limit_reached; }

void motor_task(void *argument)
{
    (void)argument;
    app_motor_task_init();
    for (;;) {
        (void)app_motor_task_receive(portMAX_DELAY);
    }
}
"""

# Sends to both queues: the struct of status arrives from two headers.
SENDER = """\
#include "app_log_task_send.h"
#include "app_motor_task_send.h"

void send(void);

void send(void)
{
    const app_motor_t motor = { .rpm = 1500 };
    const app_status_t status = { .limit_reached = true };
    BaseType_t woken = pdFALSE;

    (void)app_motor_task_send_motor(&motor, 0);
    (void)app_motor_task_send_status_from_isr(&status, &woken);
    (void)app_log_task_send_status(&status, portMAX_DELAY);
}
"""


@pytest.mark.parametrize("code", [RECEIVER, SENDER], ids=["receiver", "sender"])
def test_user_code_compiles(example, code):
    result = compile_user_code(example, code)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("code", "old", "new", "error"),
    [
        (SENDER, "send_motor(&motor", "send_motor(&status", "incompatible pointer"),
        (SENDER, "send_status_from_isr", "send_motor_from_isr", "implicit declaration"),
        (SENDER, "log_task_send_status(&status, ", "log_task_receive(", "implicit declaration"),
        (RECEIVER, "on_motor(const app_motor_t", "on_motor(const app_alarm_t", "conflicting types"),
        (RECEIVER, "task_init()", "task_send_motor(0, 0)", "implicit declaration"),
    ],
    ids=["wrong message", "not from isr", "sender receives", "wrong handler", "receiver sends"],
)
def test_wrong_user_code_does_not_compile(example, code, old, new, error):
    assert code.count(old) == 1
    result = compile_user_code(example, code.replace(old, new))
    assert result.returncode != 0
    assert error in result.stderr


# A second declaration with another linkage is an error in C++: this code compiles
# only if the headers have already declared the functions as C functions.
CXX_USER = """\
#include "app_log_task.h"
#include "app_log_task_send.h"
#include "app_motor_task.h"
#include "app_motor_task_send.h"

extern "C" {
void app_motor_task_init(void);
BaseType_t app_motor_task_receive(TickType_t wait);
void app_motor_task_on_motor(const app_motor_t *msg);
void app_motor_task_on_status(const app_status_t *msg);
BaseType_t app_motor_task_send_motor(const app_motor_t *msg, TickType_t wait);
BaseType_t app_motor_task_send_status(const app_status_t *msg, TickType_t wait);
BaseType_t app_motor_task_send_status_from_isr(const app_status_t *msg, BaseType_t *woken);
void app_log_task_init(void);
BaseType_t app_log_task_receive(TickType_t wait);
void app_log_task_on_status(const app_status_t *msg);
void app_log_task_on_alarm(const app_alarm_t *msg);
BaseType_t app_log_task_send_status(const app_status_t *msg, TickType_t wait);
BaseType_t app_log_task_send_alarm(const app_alarm_t *msg, TickType_t wait);
}
"""


def compile_cxx(directory):
    (directory / "user.cpp").write_text(CXX_USER, encoding="utf-8")
    command = [CXX_COMPILER, *CXX_FLAGS, "-I", str(FREERTOS), "-I", ".", "user.cpp"]
    return subprocess.run(command, cwd=directory, capture_output=True, text=True, check=False)


@needs_cxx
def test_functions_have_c_linkage_in_cxx(example):
    result = compile_cxx(example)
    assert result.returncode == 0, result.stderr


@needs_cxx
@pytest.mark.parametrize(
    "header",
    ["app_log_task.h", "app_log_task_send.h", "app_motor_task.h", "app_motor_task_send.h"],
)
def test_cxx_does_not_compile_without_the_guards(example, header):
    path = example / header
    text = path.read_text(encoding="utf-8")
    assert text.count('extern "C" {\n') == 1
    path.write_text(text.replace('extern "C" {\n', "").replace("\n}\n", "\n"), encoding="utf-8")
    result = compile_cxx(example)
    assert result.returncode != 0
    assert "linkage" in result.stderr
