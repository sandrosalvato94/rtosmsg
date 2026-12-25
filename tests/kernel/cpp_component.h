/* A software component written in C++, used by main.c. */

#ifndef CPP_COMPONENT_H
#define CPP_COMPONENT_H

#include "FreeRTOS.h"

#ifdef __cplusplus
extern "C" {
#endif

/* Sends a status message to log_task. */
BaseType_t cpp_send_log_status(TickType_t wait);

/* Number of status messages received by log_task. */
unsigned cpp_log_status_calls(void);

#ifdef __cplusplus
}
#endif

#endif /* CPP_COMPONENT_H */
