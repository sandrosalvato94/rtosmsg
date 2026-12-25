/* Minimal stand-in for FreeRTOS, only to check the generated code.
 * It declares what the generated code uses and nothing else. */

#ifndef FREERTOS_H
#define FREERTOS_H

#include <stdint.h>

typedef long BaseType_t;
/* Some ports have a smaller type: the tests of the size checks set it. */
#ifndef TEST_UBASE_TYPE
#define TEST_UBASE_TYPE unsigned long
#endif
typedef TEST_UBASE_TYPE UBaseType_t;
typedef uint32_t TickType_t;

typedef struct {
    void *reserved[10];
} StaticQueue_t;

#define pdFALSE ((BaseType_t)0)
#define pdTRUE ((BaseType_t)1)
#define errQUEUE_FULL ((BaseType_t)0)
#define portMAX_DELAY ((TickType_t)0xFFFFFFFFu)

#ifndef configSUPPORT_STATIC_ALLOCATION
#define configSUPPORT_STATIC_ALLOCATION 1
#endif

#endif /* FREERTOS_H */
