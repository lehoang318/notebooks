#include <fcntl.h>
#include <semaphore.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

#define SEM_NAME "/qnx_training_example"

static volatile sig_atomic_t flag_running = 1;

static void handle_sigint(int signum) {
    (void)signum;
    flag_running = 0;
}

int main(void) {
    setbuf(stdout, NULL);
    printf("**Named semaphore demo**\n\n");

    struct sigaction sa = { .sa_handler = handle_sigint };
    sigaction(SIGINT, &sa, NULL);

    sem_unlink(SEM_NAME);
    sem_t *sem = sem_open(SEM_NAME, O_CREAT | O_EXCL, S_IRUSR | S_IWUSR, 0);
    if (sem == SEM_FAILED) {
        perror("sem_open");
        return 1;
    }

    pid_t pid = fork();
    if (pid == 0) {
        while (flag_running) {
            sem_wait(sem);
            printf("[child]  Acquired semaphore, working...\n");
            sleep(1);
            printf("[child]  Done, releasing.\n");
        }
        sem_close(sem);
        _exit(0);
    }

    if (pid < 0) {
        perror("fork");
        sem_close(sem);
        sem_unlink(SEM_NAME);
        return 1;
    }

    for (int i = 0; i < 3 && flag_running; i++) {
        printf("[parent] Posting semaphore (iteration %d)...\n", i);
        sem_post(sem);
        sleep(2);
    }

    flag_running = 0;
    sem_post(sem);  // unblock child so it can check flag_running

    waitpid(pid, NULL, 0);
    sem_close(sem);
    sem_unlink(SEM_NAME);
    printf("[parent] Cleanup done.\n");

    return 0;
}
