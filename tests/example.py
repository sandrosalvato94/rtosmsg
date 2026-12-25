"""Description used by the tests of the generated code."""

from pycframe.types import Field, StructType, bool8, u16, u32

from rtosmsg import Protocol, Queue

MOTOR = StructType("motor", [Field("rpm", u32)])
STATUS = StructType("status", [Field("limit_reached", bool8)])
ALARM = StructType("alarm", [Field("code", u16)])

APP = Protocol("app", [MOTOR, STATUS, ALARM])
MOTOR_TASK = Queue("motor_task", [MOTOR, STATUS], depth=10, from_isr=[STATUS])
LOG_TASK = Queue("log_task", [STATUS, ALARM], depth=20)
QUEUES = [MOTOR_TASK, LOG_TASK]
