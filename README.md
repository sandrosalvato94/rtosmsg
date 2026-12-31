# rtosmsg

[![CI][ci-badge]][ci]

[ci]: https://github.com/sandrosalvato94/rtosmsg/actions/workflows/ci.yml
[ci-badge]: https://github.com/sandrosalvato94/rtosmsg/actions/workflows/ci.yml/badge.svg

C code generator for messages exchanged through FreeRTOS queues.

Describe messages and queues in a short Python script: `rtosmsg` writes the C code that
sends them, receives them and passes each one to its own function.

> **Status:** early versions (0.x): the description in Python and the generated C code can
> still change between releases. The tests run the generated code with the FreeRTOS kernel
> on Linux, from C and from C++. It has not been tried on real hardware yet.

## Why

The code around a FreeRTOS queue is repetitive, and the compiler does not see its most
common mistakes. With `rtosmsg`:

- **No pack and unpack functions.** Typed structs travel in the queue, not byte buffers.
- **ID and content always match.** The generated code sets and reads both.
- **A forgotten message does not go unnoticed.** Each message has its own function: if one
  is missing, the firmware does not link.
- **No wrong queue.** The send functions already know their queue and its element size.
- **No dynamic allocation.** The queues are created in static memory.
- **Separate components.** Whoever sends does not see the functions of the receiver, and
  the other way round.

## Quick start

`rtosmsg` requires Python 3.11 or later and Git:

```
python -m pip install "rtosmsg @ git+https://github.com/sandrosalvato94/rtosmsg@v0.2.0"
```

### 1. Describe messages and queues

`messages.py`:

```python
from pycframe.types import Field, StructType, bool8, u32

from rtosmsg import Protocol, Queue, generate

motor = StructType("motor", [Field("rpm", u32)])
status = StructType("status", [Field("limit_reached", bool8)])

app = Protocol("app", [motor, status])
motor_task = Queue("motor_task", [motor, status], depth=10, from_isr=[status])

generate(app, [motor_task])
```

### 2. Generate the C code

```
python messages.py
```

| File in `output/` | Content | Included by |
|-------------------|---------|-------------|
| `app_proto.h` | The structs of the messages | The other headers |
| `app_motor_task.h` | Creation of the queue, receive function, functions to write | The receiver |
| `app_motor_task_send.h` | Send functions | The senders |
| `app_motor_task.c` | The queue and the code of all the functions | To be compiled |

### 3. Receive

Write one function for each message. `app_motor_task_receive` waits for a message and
calls the right one:

```c
#include "app_motor_task.h"

void app_motor_task_on_motor(const app_motor_t *msg)
{
    motor_set_speed(msg->rpm);
}

void app_motor_task_on_status(const app_status_t *msg)
{
    if (msg->limit_reached) {
        motor_stop();
    }
}

void motor_task(void *argument)
{
    (void)argument;
    for (;;) {
        (void)app_motor_task_receive(portMAX_DELAY);
    }
}
```

Call `app_motor_task_init()` once, before any other function of the queue: for example in
`main`, before the scheduler starts.

### 4. Send

```c
#include "app_motor_task_send.h"

void start_motor(void)
{
    const app_motor_t msg = { .rpm = 1500 };

    if (app_motor_task_send_motor(&msg, pdMS_TO_TICKS(10)) != pdTRUE) {
        /* The queue is full */
    }
}
```

Messages listed in `from_isr` can also be sent from an interrupt:

```c
#include "app_motor_task_send.h"

void limit_switch_isr(void)
{
    const app_status_t msg = { .limit_reached = true };
    BaseType_t woken = pdFALSE;

    (void)app_motor_task_send_status_from_isr(&msg, &woken);
    portYIELD_FROM_ISR(woken);
}
```

## Details

### Description

- The structs come from [pycframe](https://github.com/sandrosalvato94/pycframe), which
  provides integers, floating point numbers, booleans, enums, arrays, bit fields and nested
  structs.
- Each receiving task has one queue, which can carry several messages. The same message
  can be in several queues.
- `depth` is the number of messages a queue can hold.
- Wrong descriptions, conflicts between the generated C names included, are rejected
  before any file is written.
- `generate(..., output="rte/generated")` changes the directory. A relative path starts
  from the directory where the script is launched.

### FreeRTOS

- `configSUPPORT_STATIC_ALLOCATION` must be 1. FreeRTOS then requires functions such as
  `vApplicationGetIdleTaskMemory`; in recent versions it provides them itself if
  `configKERNEL_PROVIDED_STATIC_MEMORY` is 1.
- The depth of a queue and the size of its elements must fit in `UBaseType_t`, which has
  8 bits in some ports: otherwise the generated code does not compile.
- The generated code is C99, and its headers can be included from C++. It is tested with
  FreeRTOS V11.3.3.

### Limits

- Every element of a queue takes the space of its largest message. Send and receive keep a
  copy of the message on the stack, in interrupts too.
- The functions that receive a message get a pointer that is valid only during the call.
- The files of a queue that is renamed or removed are not deleted.
- The handle of a queue is private to the generated code: FreeRTOS functions that need
  it, such as queue sets or `uxQueueMessagesWaiting`, cannot be used.
- Names are not compared with the macros of FreeRTOS and of the C library: a field named
  `pdTRUE` or `NULL` gives code that does not compile.
- All the messages of a firmware are in one `Protocol`, so every component that uses a
  queue sees the structs of all the messages.

### Testing your components

A component that sends messages can be tested alone with CMock, by replacing
`app_motor_task_send.h`: see the
[example](tests/ceedling/test/test_mocked_sender.c). The header of the receiver is less
suitable, because its mock also defines the functions you write.

## Development

What changes in each version is in the [changelog](CHANGELOG.md).

The checks run on Linux. On Windows they run inside WSL, which needs Python 3.13 and 3.11
with `venv`, `rsync`, Git, GCC and G++. From the root of the repository:

```powershell
wsl -e bash scripts/check.sh
```

The script copies the project to `~/rtosmsg`, in the Linux file system, and creates a
virtual environment there for each version of Python. Then it runs the linter, the
formatting check and the tests. It needs an internet connection.

Elsewhere, with Python 3.11 or later and `venv`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/check.py
```

If GCC or Clang is on the PATH, the tests also check the generated code with the C compiler
and, where there is one, with the C++ compiler.

- [Workflow](docs/workflow.md): working rules of the project.
- [Decisions](docs/decisions.md): log of the decisions taken and still open.

## License

[MIT](LICENSE)
