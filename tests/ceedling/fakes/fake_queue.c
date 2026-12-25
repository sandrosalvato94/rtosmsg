#include "fake_queue.h"

#include <assert.h>
#include <stddef.h>
#include <string.h>

#include "queue.h"

struct QueueDefinition {
    uint8_t *storage;
    UBaseType_t length;
    UBaseType_t item_size;
    UBaseType_t first;
    UBaseType_t count;
};

TickType_t fake_queue_last_wait;

QueueHandle_t xQueueCreateStatic(
    UBaseType_t length, UBaseType_t item_size, uint8_t *storage, StaticQueue_t *control)
{
    /* As in FreeRTOS, the state of the queue is in the memory of the caller. */
    QueueHandle_t queue = (QueueHandle_t)control;

    assert(sizeof(*queue) <= sizeof(*control));
    queue->storage = storage;
    queue->length = length;
    queue->item_size = item_size;
    queue->first = 0;
    queue->count = 0;
    return queue;
}

static BaseType_t push(QueueHandle_t queue, const void *item)
{
    UBaseType_t position;

    assert(queue != NULL);
    if (queue->count == queue->length) {
        return errQUEUE_FULL;
    }
    position = (queue->first + queue->count) % queue->length;
    memcpy(&queue->storage[position * queue->item_size], item, queue->item_size);
    queue->count++;
    return pdTRUE;
}

BaseType_t xQueueSend(QueueHandle_t queue, const void *item, TickType_t wait)
{
    fake_queue_last_wait = wait;
    return push(queue, item);
}

BaseType_t xQueueSendFromISR(QueueHandle_t queue, const void *item, BaseType_t *woken)
{
    const BaseType_t result = push(queue, item);

    if (result == pdTRUE) {
        *woken = pdTRUE;
    }
    return result;
}

BaseType_t xQueueReceive(QueueHandle_t queue, void *item, TickType_t wait)
{
    assert(queue != NULL);
    fake_queue_last_wait = wait;
    if (queue->count == 0) {
        return pdFALSE;
    }
    memcpy(item, &queue->storage[queue->first * queue->item_size], queue->item_size);
    queue->first = (queue->first + 1) % queue->length;
    queue->count--;
    return pdTRUE;
}
