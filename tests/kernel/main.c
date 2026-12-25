/* Runs the generated code with the real FreeRTOS kernel, in its port for Linux.
 *
 * - motor_task (high priority) receives from the queue with the same name;
 * - driver (medium priority) sends the messages and checks what happens;
 * - log_task (low priority) receives only in the last test;
 * - the tick hook, which runs as an interrupt, sends the status messages;
 * - cpp_component.cpp, written in C++, sends and receives the status of log_task. */

#include <stdio.h>
#include <stdlib.h>

#include "FreeRTOS.h"
#include "task.h"

#include "app_log_task.h"
#include "app_log_task_send.h"
#include "app_motor_task.h"
#include "app_motor_task_send.h"
#include "cpp_component.h"

#define LOG_TASK_DEPTH 20u
#define MESSAGES 5000u
#define INTERRUPTS 200u

#define CHECK(condition) \
    do { \
        if (!(condition)) { \
            check_failed(#condition, __LINE__); \
        } \
    } while (0)

static StackType_t motor_stack[configMINIMAL_STACK_SIZE];
static StackType_t driver_stack[configMINIMAL_STACK_SIZE];
static StackType_t log_stack[configMINIMAL_STACK_SIZE];
static StaticTask_t motor_control;
static StaticTask_t driver_control;
static StaticTask_t log_control;

static volatile unsigned motor_calls;
static volatile unsigned motor_status_calls;
static volatile unsigned alarm_calls;
static volatile unsigned wrong_contents;
static volatile uint32_t last_rpm;

static volatile unsigned interrupts_to_send;
static volatile unsigned interrupts_refused;
static volatile BaseType_t interrupt_woken;
static volatile BaseType_t log_task_enabled = pdFALSE;

void check_failed(const char *what, int line)
{
    fprintf(stderr, "FAILED at line %d: %s\n", line, what);
    _Exit(1);
}

static void passed(const char *test)
{
    taskENTER_CRITICAL();
    printf("ok: %s\n", test);
    fflush(stdout);
    taskEXIT_CRITICAL();
}

void app_motor_task_on_motor(const app_motor_t *msg)
{
    last_rpm = msg->rpm;
    motor_calls++;
}

void app_motor_task_on_status(const app_status_t *msg)
{
    if (!msg->limit_reached) {
        wrong_contents++;
    }
    motor_status_calls++;
}

void app_log_task_on_alarm(const app_alarm_t *msg)
{
    /* The driver numbers the alarms from 0. */
    if (msg->code != (uint16_t)alarm_calls) {
        wrong_contents++;
    }
    alarm_calls++;
}

void vApplicationTickHook(void);

void vApplicationTickHook(void)
{
    const app_status_t msg = { .limit_reached = true };
    BaseType_t woken = pdFALSE;

    if (interrupts_to_send > 0) {
        if (app_motor_task_send_status_from_isr(&msg, &woken) != pdTRUE) {
            interrupts_refused++;
        }
        interrupt_woken = woken;
        interrupts_to_send--;
    }
}

static void send_alarm(unsigned number, TickType_t wait)
{
    const app_alarm_t alarm = { .code = (uint16_t)number };

    CHECK(app_log_task_send_alarm(&alarm, wait) == pdTRUE);
}

static void send_motor(uint32_t rpm)
{
    const app_motor_t motor = { .rpm = rpm };

    CHECK(app_motor_task_send_motor(&motor, portMAX_DELAY) == pdTRUE);
}

static void test_waiting_task(void)
{
    send_motor(0x12345678u);
    CHECK(motor_calls == 1);
    CHECK(last_rpm == 0x12345678u);
    passed("a waiting task receives the message at once");
}

static void test_interrupt(void)
{
    interrupts_to_send = 1;
    while (motor_status_calls == 0) {
        vTaskDelay(1);
    }
    CHECK(interrupt_woken == pdTRUE);
    CHECK(interrupts_refused == 0);
    passed("a message sent from an interrupt wakes the task");
}

static void test_receive_timeout(void)
{
    const TickType_t start = xTaskGetTickCount();

    CHECK(app_log_task_receive(30) == pdFALSE);
    CHECK(xTaskGetTickCount() - start >= 30);
    passed("receive waits for the given ticks if the queue is empty");
}

static void test_full_queue(void)
{
    const app_status_t status = { .limit_reached = true };
    TickType_t start;
    unsigned i;

    for (i = 0; i < LOG_TASK_DEPTH; i++) {
        send_alarm(i, 0);
    }
    CHECK(app_log_task_send_status(&status, 0) == errQUEUE_FULL);
    start = xTaskGetTickCount();
    CHECK(app_log_task_send_status(&status, 15) == errQUEUE_FULL);
    CHECK(xTaskGetTickCount() - start >= 15);
    passed("a full queue refuses a message, at once or after the given ticks");

    for (i = 0; i < LOG_TASK_DEPTH; i++) {
        CHECK(app_log_task_receive(0) == pdTRUE);
    }
    CHECK(app_log_task_receive(0) == pdFALSE);
    CHECK(alarm_calls == LOG_TASK_DEPTH);
    CHECK(cpp_log_status_calls() == 0);
    CHECK(wrong_contents == 0);
    passed("the other messages arrive in order");
}

static void test_cpp_component(void)
{
    CHECK(cpp_send_log_status(0) == pdTRUE);
    CHECK(app_log_task_receive(0) == pdTRUE);
    CHECK(cpp_log_status_calls() == 1);
    passed("a component written in C++ sends and receives a message");
}

static void test_many_messages(void)
{
    unsigned i;

    log_task_enabled = pdTRUE;
    interrupts_to_send = INTERRUPTS;
    for (i = 0; i < MESSAGES; i++) {
        /* log_task has a lower priority: the queue fills up and the driver waits. */
        send_alarm(LOG_TASK_DEPTH + i, portMAX_DELAY);
        send_motor(i);
        CHECK(last_rpm == i);
        if (i % 100 == 0) {
            vTaskDelay(5);
        }
    }
    while (alarm_calls < LOG_TASK_DEPTH + MESSAGES || motor_status_calls < 1 + INTERRUPTS) {
        vTaskDelay(1);
    }
    CHECK(motor_calls == 1 + MESSAGES);
    CHECK(interrupts_refused == 0);
    CHECK(wrong_contents == 0);
    passed("many messages from tasks and interrupts arrive, all in order");
}

static void motor_task(void *argument)
{
    (void)argument;
    for (;;) {
        (void)app_motor_task_receive(portMAX_DELAY);
    }
}

static void log_task(void *argument)
{
    (void)argument;
    for (;;) {
        if (log_task_enabled) {
            (void)app_log_task_receive(portMAX_DELAY);
        } else {
            vTaskDelay(1);
        }
    }
}

static void driver(void *argument)
{
    (void)argument;
    test_waiting_task();
    test_interrupt();
    test_receive_timeout();
    test_full_queue();
    test_cpp_component();
    test_many_messages();
    _Exit(0);
}

int main(void)
{
    app_motor_task_init();
    app_log_task_init();
    (void)xTaskCreateStatic(
        motor_task, "motor", configMINIMAL_STACK_SIZE, NULL, 3, motor_stack, &motor_control);
    (void)xTaskCreateStatic(
        driver, "driver", configMINIMAL_STACK_SIZE, NULL, 2, driver_stack, &driver_control);
    (void)xTaskCreateStatic(
        log_task, "log", configMINIMAL_STACK_SIZE, NULL, 1, log_stack, &log_control);
    vTaskStartScheduler();
    return 1; /* The scheduler never returns */
}
