# QNX - Session 4
## Signals
* [Signal flow](./illustrations/signals-flow.md) — how signals travel from sender to target
  * Default action: terminate the process
  * Custom handler via `sigaction()` — catch and handle
  * Blocked: signal stays pending until unblocked

* [Signal mask and pending signals](./illustrations/signals-mask.md) — `sigprocmask()` controls which signals are blocked

* API Overview
  ```
  #include <signal.h>

  // Recommended: POSIX sigaction
  int sigaction(int sig, const struct sigaction *act, struct sigaction *oact);

  // Older ANSI C99: signal()
  sighandler_t signal(int signum, sighandler_t handler);
  ```

* [How do we send a signal?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/k/kill.html)
  * To a process: `kill(pid, signum)`
  * To a thread: `pthread_kill(thread, signum)`

* [How do we block signals?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/s/sigprocmask.html)
  * `sigprocmask(SIG_BLOCK, &new_set, NULL)` — add signals to the blocked set
  * `sigprocmask(SIG_UNBLOCK, &new_set, NULL)` — remove signals from the blocked set
  * Blocked signals are kept pending and delivered when unblocked

* [How do we detect signal termination?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/w/wait.html#wait__StatusMacros)
  * `WIFSIGNALED(status)` — true if child was terminated by an uncaught signal
  * `WTERMSIG(status)` — the signal number that terminated the child
  * `WEXITSTATUS(status)` — the exit code if `WIFEXITED(status)` is true

* [The eight special signals cannot be ignored or caught](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/ipc_Special_signals.html)
  * `SIGKILL` (9) and `SIGSTOP` (19) can never be caught, blocked, or ignored

## Shared Memory IPC
* [Shared memory overview](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/ipc_Shared_memory.html)
  * Shared memory is the fastest IPC mechanism
  * Two or more processes map the same physical memory pages into their virtual address spaces
  * **Unsynchronized** by design — must be paired with mutexes or semaphores for coordination

* [Shared memory workflow](./illustrations/shm-workflow.md) — visual diagram of host and guest steps

* Host Process
  1. `shm_open(name, O_CREAT | O_RDWR, mode)` — create a shared memory object
     * On Linux, this creates a file under `/dev/shm/` (a tmpfs mount)
     * On QNX, the object lives in the process manager's pathname namespace
  2. `ftruncate(fd, size)` — set the object's size (initially zero)
  3. `mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0)` — map into virtual address space
  4. Read/Write via the returned pointer
  5. `munmap(ptr, size)` — unmap when done
  6. `close(fd)` — close the file descriptor
  7. `shm_unlink(name)` — remove the shared memory object (happens after all mappings are gone)

* Guest Process
  1. `shm_open(name, O_RDWR)` — open the existing object
  2. `mmap(...)` — map into virtual address space
  3. Read/Write
  4. `munmap(...)` — unmap
  5. `close(fd)` — close file descriptor

* [The shared memory backing file](./illustrations/shm-file.md)
  * The `shm_open()` object is backed by a kernel-managed file-like object
  * On Linux: visible as `/dev/shm/<name>`
  * On QNX: the object is managed within the process manager (`procnto`), not directly visible as a regular file
  * The object persists until `shm_unlink()` is called and all processes have unmapped/closed it

* Synchronizing shared memory
  * Use process-shared mutexes (`PTHREAD_PROCESS_SHARED`) stored in the shared memory region
  * Or use named/unnamed semaphores with `pshared` enabled
  * See [deadlock.c](./samples/deadlock.c) for an example with process-shared mutexes

## Sockets
* When processes are on different ECUs, shared memory is not possible — use sockets instead

* UDP (connectionless, datagram-based)
  ```
  // Sender
  int sock = socket(AF_INET, SOCK_DGRAM, 0);
  sendto(sock, &msg, sizeof(msg), 0, (struct sockaddr*)&dest, sizeof(dest));
  close(sock);

  // Receiver
  int sock = socket(AF_INET, SOCK_DGRAM, 0);
  bind(sock, (struct sockaddr*)&addr, sizeof(addr));
  recvfrom(sock, &buf, sizeof(buf), 0, NULL, NULL);
  close(sock);
  ```

* TCP (connection-oriented, stream-based)
  ```
  // Server
  int sock = socket(AF_INET, SOCK_STREAM, 0);
  bind(sock, ...);
  listen(sock, 1);
  int client = accept(sock, NULL, NULL);
  recv(client, &buf, sizeof(buf), 0);
  close(client); close(sock);

  // Client
  int sock = socket(AF_INET, SOCK_STREAM, 0);
  connect(sock, (struct sockaddr*)&server, sizeof(server));
  send(sock, &msg, sizeof(msg), 0);
  close(sock);
  ```

* **Byte order:** Network byte order is big-endian. Use conversion functions:
  * `htonl()` / `ntohl()` — 32-bit host-to-network / network-to-host
  * `htons()` / `ntohs()` — 16-bit host-to-network / network-to-host
  * **Common bug:** Forgetting to convert causes corrupted data on little-endian systems

## Sample Applications
* [signal_demo](./samples/signal_demo.c) — `kill()` + `sigaction()` + `WIFSIGNALED`/`WTERMSIG`
  * `$ make signal_demo`
  * `$ ./signal_demo.bin`
* [deadlock.c](./samples/deadlock.c) — shared memory + process-shared mutexes + fork + signal for cleanup
  * `$ make deadlock`
  * `$ ./deadlock.bin`
