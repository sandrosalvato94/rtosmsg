/* The generated code calls FreeRTOS as expected. CMock replaces queue.h. */

#include "unity.h"

#include <string.h>

#include "app_log_task.h"
#include "app_motor_task.h"
#include "app_motor_task_send.h"
#include "mock_queue.h"

#define HANDLE ((QueueHandle_t)0x1000)

static int calls;

void app_motor_task_on_motor(const app_motor_t *msg)
{
    (void)msg;
    calls++;
}

void app_motor_task_on_status(const app_status_t *msg)
{
    (void)msg;
    calls++;
}

void app_log_task_on_status(const app_status_t *msg)
{
    (void)msg;
    calls++;
}

void app_log_task_on_alarm(const app_alarm_t *msg)
{
    (void)msg;
    calls++;
}

static void init_queues(void)
{
    /* The size of the elements is private: test_messages.c checks it. */
    xQueueCreateStatic_ExpectAndReturn(10, 0, NULL, NULL, HANDLE);
    xQueueCreateStatic_IgnoreArg_item_size();
    xQueueCreateStatic_IgnoreArg_storage();
    xQueueCreateStatic_IgnoreArg_control();
    app_motor_task_init();

    xQueueCreateStatic_ExpectAndReturn(20, 0, NULL, NULL, HANDLE);
    xQueueCreateStatic_IgnoreArg_item_size();
    xQueueCreateStatic_IgnoreArg_storage();
    xQueueCreateStatic_IgnoreArg_control();
    app_log_task_init();
}

void setUp(void)
{
    calls = 0;
    init_queues();
}

void tearDown(void)
{
}

void test_send_uses_the_queue_and_returns_the_result(void)
{
    const app_motor_t motor = { .rpm = 1 };

    xQueueSend_ExpectAndReturn(HANDLE, NULL, 50, errQUEUE_FULL);
    xQueueSend_IgnoreArg_item();
    TEST_ASSERT_EQUAL(errQUEUE_FULL, app_motor_task_send_motor(&motor, 50));
}

void test_send_from_an_interrupt_uses_the_function_for_interrupts(void)
{
    const app_status_t status = { .limit_reached = true };
    BaseType_t woken = pdFALSE;

    xQueueSendFromISR_ExpectAndReturn(HANDLE, NULL, &woken, pdTRUE);
    xQueueSendFromISR_IgnoreArg_item();
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_send_status_from_isr(&status, &woken));
}

/* The ID is the first byte of an element. No message has the ID 255. */
static BaseType_t receive_unknown_id(QueueHandle_t queue, void *item, TickType_t wait, int count)
{
    (void)queue;
    (void)wait;
    (void)count;
    memset(item, 0xFF, 1);
    return pdTRUE;
}

void test_an_unknown_id_is_ignored(void)
{
    xQueueReceive_Stub(receive_unknown_id);
    TEST_ASSERT_EQUAL(pdTRUE, app_motor_task_receive(0));
    TEST_ASSERT_EQUAL(pdTRUE, app_log_task_receive(0));
    TEST_ASSERT_EQUAL_INT(0, calls);
}
