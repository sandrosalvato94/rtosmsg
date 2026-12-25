/* A software component that sends messages can be tested alone: CMock replaces
 * the generated header for the senders. */

#include "unity.h"

#include "mock_app_motor_task_send.h"

/* Example of code of the user. */
static bool stop_motor(void)
{
    const app_motor_t motor = { .rpm = 0 };

    return app_motor_task_send_motor(&motor, 5) == pdTRUE;
}

void setUp(void)
{
}

void tearDown(void)
{
}

void test_the_component_sends_the_message(void)
{
    const app_motor_t expected = { .rpm = 0 };

    app_motor_task_send_motor_ExpectAndReturn(&expected, 5, pdTRUE);
    TEST_ASSERT_TRUE(stop_motor());
}

void test_the_component_handles_a_full_queue(void)
{
    const app_motor_t expected = { .rpm = 0 };

    app_motor_task_send_motor_ExpectAndReturn(&expected, 5, errQUEUE_FULL);
    TEST_ASSERT_FALSE(stop_motor());
}
