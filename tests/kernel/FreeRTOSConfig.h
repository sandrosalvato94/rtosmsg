/* Configuration of the FreeRTOS port for Linux used by the test. */

#ifndef FREERTOS_CONFIG_H
#define FREERTOS_CONFIG_H

void check_failed(const char *what, int line);

#define configASSERT(condition) \
    do { \
        if (!(condition)) { \
            check_failed("configASSERT: " #condition, __LINE__); \
        } \
    } while (0)

#define configUSE_PREEMPTION 1
#define configUSE_IDLE_HOOK 0
#define configUSE_TICK_HOOK 1
#define configUSE_MUTEXES 0
#define configUSE_TIMERS 0
#define configTICK_RATE_HZ 1000
#define configTICK_TYPE_WIDTH_IN_BITS TICK_TYPE_WIDTH_64_BITS
#define configMAX_PRIORITIES 5
#define configMAX_TASK_NAME_LEN 16
#define configMINIMAL_STACK_SIZE ((unsigned short)(65536 / sizeof(unsigned long)))

/* No heap: the generated code must work without dynamic allocation. */
#define configSUPPORT_STATIC_ALLOCATION 1
#define configSUPPORT_DYNAMIC_ALLOCATION 0
#define configKERNEL_PROVIDED_STATIC_MEMORY 1

#define INCLUDE_vTaskDelay 1
#define INCLUDE_vTaskSuspend 1

#endif /* FREERTOS_CONFIG_H */
