#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static volatile sig_atomic_t flag_sigusr1 = 0;

static void handle_sigusr1(int signum) {
    (void)signum;
    flag_sigusr1 = 1;
}

static void demonstrate_kill_and_waitpid(void) {
    printf("\n=== Demo: kill() + waitpid() + WIFSIGNALED ===\n");

    pid_t pid = fork();
    if (pid == 0) {
        printf("[child] Sleeping, parent will send SIGTERM...\n");
        pause();
        printf("[child] This should never print (SIGTERM kills by default)\n");
        _exit(0);
    }
    sleep(1);
    printf("[parent] Sending SIGTERM to child %d...\n", pid);
    kill(pid, SIGTERM);

    int status;
    waitpid(pid, &status, 0);
    printf("[parent] WIFEXITED=%d WEXITSTATUS=%d\n", WIFEXITED(status), WEXITSTATUS(status));
    printf("[parent] WIFSIGNALED=%d WTERMSIG=%d (SIGTERM=%d)\n",
           WIFSIGNALED(status), WTERMSIG(status), SIGTERM);
}

static void demonstrate_caught_signal(void) {
    printf("\n=== Demo: Catching a signal with sigaction() ===\n");

    pid_t pid = fork();
    if (pid == 0) {
        struct sigaction sa = { .sa_handler = handle_sigusr1 };
        sigaction(SIGUSR1, &sa, NULL);
        printf("[child] Waiting for SIGUSR1 via pause()...\n");
        pause();
        printf("[child] pause() returned (SIGUSR1 was caught)\n");
        _exit(42);
    }
    sleep(1);
    printf("[parent] Sending SIGUSR1 to child %d...\n", pid);
    kill(pid, SIGUSR1);

    int status;
    waitpid(pid, &status, 0);
    printf("[parent] WIFEXITED=%d WEXITSTATUS=%d (expected 42)\n",
           WIFEXITED(status), WEXITSTATUS(status));
}

static void demonstrate_uncatchable(void) {
    printf("\n=== Demo: SIGKILL cannot be caught ===\n");

    pid_t pid = fork();
    if (pid == 0) {
        struct sigaction sa = { .sa_handler = handle_sigusr1 };
        if (0 != sigaction(SIGKILL, &sa, NULL)) {
            printf("[child] sigaction(SIGKILL) failed: %s (expected)\n", strerror(errno));
        }
        pause();
        printf("[child] This should never print (SIGKILL kills immediately)\n");
        _exit(0);
    }
    sleep(1);
    printf("[parent] Sending SIGKILL to child %d...\n", pid);
    kill(pid, SIGKILL);

    int status;
    waitpid(pid, &status, 0);
    printf("[parent] WIFSIGNALED=%d WTERMSIG=%d (SIGKILL=%d)\n",
           WIFSIGNALED(status), WTERMSIG(status), SIGKILL);
}

int main(void) {
    printf("**Signal sender/receiver demo**\n\n");

    demonstrate_kill_and_waitpid();
    demonstrate_caught_signal();
    demonstrate_uncatchable();

    printf("\nDone.\n");
    return 0;
}
