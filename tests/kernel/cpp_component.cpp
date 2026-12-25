/* The generated headers can be used from C++: this file calls a send function
 * and defines a function that the generated C code calls. Without extern "C" in
 * the headers, the test would not link. */

#include "cpp_component.h"

#include "app_log_task.h"
#include "app_log_task_send.h"

static unsigned status_calls;

void app_log_task_on_status(const app_status_t *msg)
{
    if (msg->limit_reached) {
        status_calls++;
    }
}

BaseType_t cpp_send_log_status(TickType_t wait)
{
    app_status_t status = {};

    status.limit_reached = true;
    return app_log_task_send_status(&status, wait);
}

unsigned cpp_log_status_calls(void)
{
    return status_calls;
}
