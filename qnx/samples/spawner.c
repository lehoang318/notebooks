#include <errno.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

extern char **environ;

static void spawn_child(const char *path, char *const argv[], int nozombie) {
    posix_spawnattr_t attr;
    posix_spawnattr_init(&attr);

    if (nozombie) {
        short flags;
        posix_spawnattr_getflags(&attr, &flags);
#ifdef __QNX__
        flags |= POSIX_SPAWN_NOZOMBIE;
#else
        printf("[parent] (POSIX_SPAWN_NOZOMBIE is QNX-specific; skipping on this platform)\n");
#endif
        posix_spawnattr_setflags(&attr, flags);
    }

    pid_t child_pid;
    int ret = posix_spawn(&child_pid, path, NULL, &attr, argv, environ);
    posix_spawnattr_destroy(&attr);

    if (ret != 0) {
        fprintf(stderr, "posix_spawn failed: %s\n", strerror(ret));
        return;
    }

    printf("[parent] Spawned child PID %d (%s nozombie=%d)\n",
           child_pid, path, nozombie);

    int status;
    pid_t waited = waitpid(child_pid, &status, 0);

    if (waited == -1) {
        printf("[parent] waitpid for PID %d failed: %s\n", child_pid, strerror(errno));
        return;
    }

    printf("[parent] PID %d exited with status %d\n", child_pid, WEXITSTATUS(status));
}

int main(void) {
    printf("**Process spawner with posix_spawn**\n\n");

    printf("--- Spawning child to list /tmp (WITHOUT nozombie) ---\n");
    char *argv1[] = { "/bin/ls", "/tmp", NULL };
    spawn_child("/bin/ls", argv1, 0);

    printf("\n--- Spawning child that exits quickly (WITH nozombie) ---\n");
    char *argv2[] = { "/bin/true", NULL };
    spawn_child("/bin/true", argv2, 1);

    printf("\n--- Spawning child that fails (exit code 42) ---\n");
    char *argv3[] = { "/bin/sh", "-c", "exit 42", NULL };
    spawn_child("/bin/sh", argv3, 0);

    printf("\nAll children finished.\n");
    return 0;
}
