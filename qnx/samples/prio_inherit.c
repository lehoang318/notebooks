#include <errno.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static pthread_mutex_t mutex_normal;
static pthread_mutex_t mutex_inherit;

typedef struct {
    const char *name;
    int id;
    pthread_mutex_t *lock;
} thread_arg_t;

static void *worker(void *arg) {
    thread_arg_t *a = (thread_arg_t *)arg;
    printf("[%s] Attempting to lock...\n", a->name);
    pthread_mutex_lock(a->lock);
    printf("[%s] Acquired lock, working...\n", a->name);
    sleep(1);
    pthread_mutex_unlock(a->lock);
    printf("[%s] Released lock.\n", a->name);
    return NULL;
}

int main(void) {
    printf("**Priority inheritance mutex demo**\n\n");
    printf("This example shows the API setup for PTHREAD_PRIO_INHERIT.\n");
    printf("On a real-time OS (QNX, PREEMPT_RT Linux) with SCHED_FIFO threads\n");
    printf("at different priorities, the inheritance protocol prevents\n");
    printf("priority inversion by boosting the lock-holder's effective priority.\n\n");

    pthread_mutexattr_t attr_normal;
    pthread_mutexattr_init(&attr_normal);

    pthread_mutexattr_t attr_inherit;
    pthread_mutexattr_init(&attr_inherit);
    pthread_mutexattr_setprotocol(&attr_inherit, PTHREAD_PRIO_INHERIT);

    pthread_mutex_init(&mutex_normal, &attr_normal);
    pthread_mutex_init(&mutex_inherit, &attr_inherit);

    pthread_mutexattr_destroy(&attr_normal);
    pthread_mutexattr_destroy(&attr_inherit);

    printf("=== Mutex WITHOUT priority inheritance (NORMAL) ===\n");
    {
        pthread_t t1, t2;
        thread_arg_t a1 = { .name = "worker-NORMAL-A", .id = 1, .lock = &mutex_normal };
        thread_arg_t a2 = { .name = "worker-NORMAL-B", .id = 2, .lock = &mutex_normal };
        pthread_create(&t1, NULL, worker, &a1);
        pthread_create(&t2, NULL, worker, &a2);
        pthread_join(t1, NULL);
        pthread_join(t2, NULL);
    }

    printf("\n=== Mutex WITH priority inheritance (PTHREAD_PRIO_INHERIT) ===\n");
    {
        pthread_t t1, t2;
        thread_arg_t a1 = { .name = "worker-INHERIT-A", .id = 1, .lock = &mutex_inherit };
        thread_arg_t a2 = { .name = "worker-INHERIT-B", .id = 2, .lock = &mutex_inherit };
        pthread_create(&t1, NULL, worker, &a1);
        pthread_create(&t2, NULL, worker, &a2);
        pthread_join(t1, NULL);
        pthread_join(t2, NULL);
    }

    pthread_mutex_destroy(&mutex_normal);
    pthread_mutex_destroy(&mutex_inherit);

    printf("\nDone. On a real-time system with SCHED_FIFO priorities,\n");
    printf("the PTHREAD_PRIO_INHERIT version would prevent priority inversion.\n");
    return 0;
}
