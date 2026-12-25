/* A queue that really copies the messages, with the sizes given by the code
 * under test. It never waits: the requested ticks are only recorded. */

#ifndef FAKE_QUEUE_H
#define FAKE_QUEUE_H

#include "FreeRTOS.h"

/* Ticks requested by the last send or receive from a task. */
extern TickType_t fake_queue_last_wait;

#endif /* FAKE_QUEUE_H */
