/* Messages travel from the send functions to the functions of the user. */

#include "unity.h"

#include "app_log_task.h"
#include "app_log_task_send.h"
#include "app_motor_task.h"
#include "app_motor_task_send.h"
#include "fake_queue.h"

#define MOTOR_TASK_DEPTH 10
#define LOG_TASK_DEPTH 20

static int motor_calls;
static int motor_status_calls;
static int log_status_calls;
static int log_alarm_calls;
static app_motor_t last_motor;
static app_status_t last_status;
static app_alarm_t last_alarm;

void app_motor_task_on_motor(const app_motor_t *msg)
{
    motor_calls++;
    last_motor = *msg;
}

void app_motor_task_on_status(const app_status_t *msg)
{
    motor_status_calls++;
    last_status = *msg;
}

void app_log_task_on_status(const app_status_t *msg)
{
    log_status_calls++;
    last_status = *msg;
}

void app_log_task_on_alarm(const app_alarm_t *msg)
{
    log_alarm_calls++;
    last_alarm = *msg;
}

static void check_calls(int motor, int motor_status, int log_status, int log_alarm)
{
    TEST_ASSERT_EQUAL_INT_MESSAGE(motor, motor_calls, "motor_task: motor");
    TEST_ASSERT_EQUAL_INT_MESSAGE(motor_status, motor_status_calls, "motor_task: status");
    TEST_ASSERT_EQUAL_INT_MESSAGE(log_status, log_status_calls, "log_task: status");
    TEST_ASSERT_EQUAL_INT_MESSAGE(log_alarm, log_alarm_calls, "log_task: alarm");
}

void setUp(void)
{
    motor_calls = 0;
    motor_status_calls = 0;
    log_status_calls = 0;
    log_alarm_calls = 0;
    app_motor_task_init();
    app_log_task_init();
}

void tearDown(void)
{
}

void test_motor_reaches_its_function(void)
{
    const app_motor_t motor = { .rpm = 0x12345678u };

    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_motor(&motor, 0));
    check_calls(0, 0, 0, 0);
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    check_calls(1, 0, 0, 0);
    TEST_ASSERT_EQUAL_HEX32(0x12345678u, last_motor.rpm);
}

void test_status_reaches_only_the_queue_it_is_sent_to(void)
{
    const app_status_t status = { .limit_reached = true };

    TEST_ASSERT_EQUAL(pdTRUE, app_log_task_send_status(&status, 0));
    TEST_ASSERT_EQUAL(pdFALSE, app_motor_task_receive(0));
    TEST_ASSERT_EQUAL(pdTRUE, app_log_task_receive(0));
    check_calls(0, 0, 1, 0);
    TEST_ASSERT_TRUE(last_status.limit_reached);

    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_status(&status, 0));
    TEST_ASSERT_EQUAL(pdFALSE, app_log_task_receive(0));
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    check_calls(0, 1, 1, 0);
}

void test_alarm_reaches_its_function(void)
{
    const app_alarm_t alarm = { .code = 0xBEEFu };

    TEST_ASSERT_EQUAL(pdTRUE, app_log_task_send_alarm(&alarm, 0));
    TEST_ASSERT_EQUAL(pdTRUE, app_log_task_receive(0));
    check_calls(0, 0, 0, 1);
    TEST_ASSERT_EQUAL_HEX16(0xBEEFu, last_alarm.code);
}

void test_status_can_be_sent_from_an_interrupt(void)
{
    const app_status_t status = { .limit_reached = true };
    BaseType_t woken = pdFALSE;

    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_status_from_isr(&status, &woken));
    TEST_ASSERT_EQUAL(pdTRUE, woken);
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    check_calls(0, 1, 0, 0);
    TEST_ASSERT_TRUE(last_status.limit_reached);
}

void test_the_message_is_copied_when_it_is_sent(void)
{
    app_motor_t motor = { .rpm = 100 };

    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_motor(&motor, 0));
    motor.rpm = 200;
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    TEST_ASSERT_EQUAL_UINT32(100, last_motor.rpm);
}

void test_messages_arrive_in_order(void)
{
    const app_status_t status = { .limit_reached = true };
    app_motor_t motor = { .rpm = 1 };

    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_motor(&motor, 0));
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_status(&status, 0));
    motor.rpm = 2;
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_motor(&motor, 0));

    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    check_calls(1, 0, 0, 0);
    TEST_ASSERT_EQUAL_UINT32(1, last_motor.rpm);
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    check_calls(1, 1, 0, 0);
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    check_calls(2, 1, 0, 0);
    TEST_ASSERT_EQUAL_UINT32(2, last_motor.rpm);
}

void test_nothing_is_called_if_the_queue_is_empty(void)
{
    TEST_ASSERT_EQUAL(pdFALSE, app_motor_task_receive(0));
    TEST_ASSERT_EQUAL(pdFALSE, app_log_task_receive(0));
    check_calls(0, 0, 0, 0);
}

void test_a_full_queue_refuses_messages_and_keeps_the_others(void)
{
    const app_status_t status = { .limit_reached = true };
    BaseType_t woken = pdFALSE;
    app_motor_t motor;
    uint32_t i;

    for (i = 0; i < MOTOR_TASK_DEPTH; i++) {
        motor.rpm = 0xA0000000u + i;
        TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_motor(&motor, 0));
    }
    TEST_ASSERT_EQUAL(errQUEUE_FULL, app_motor_task_send_motor(&motor, 0));
    TEST_ASSERT_EQUAL(errQUEUE_FULL, app_motor_task_send_status_from_isr(&status, &woken));
    TEST_ASSERT_EQUAL(pdFALSE, woken);

    for (i = 0; i < MOTOR_TASK_DEPTH; i++) {
        TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
        TEST_ASSERT_EQUAL_HEX32(0xA0000000u + i, last_motor.rpm);
    }
    TEST_ASSERT_EQUAL(pdFALSE, app_motor_task_receive(0));
    check_calls(MOTOR_TASK_DEPTH, 0, 0, 0);
}

void test_each_queue_has_its_own_depth(void)
{
    const app_alarm_t alarm = { .code = 1 };
    int sent = 0;

    while (app_log_task_send_alarm(&alarm, 0) == pdTRUE) {
        sent++;
    }
    TEST_ASSERT_EQUAL_INT(LOG_TASK_DEPTH, sent);
}

void test_the_ticks_are_passed_to_freertos(void)
{
    const app_motor_t motor = { .rpm = 1 };

    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_motor(&motor, 123));
    TEST_ASSERT_EQUAL_UINT32(123, fake_queue_last_wait);
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(portMAX_DELAY));
    TEST_ASSERT_EQUAL_UINT32(portMAX_DELAY, fake_queue_last_wait);
}
