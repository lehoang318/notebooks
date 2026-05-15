# QNX - Session 5
## Build System (Makefile)
* The project uses GNU Make with pattern rules

* Anatomy of a Makefile rule
  ```
  target: dependencies
  <TAB>recipe
  ```

* Our project's Makefile
  * Defines variables for compiler flags: `CFLAGS = -Wall -g -D _GNU_SOURCE`
  * Each target is a binary (`.bin` extension) built from one or more C sources
  * Threaded programs link with `-lpthread`
  * Common tasks:
    * `$ make` or `$ make all` — build every target
    * `$ make <target>` — build a specific target (e.g., `make spawner`)
    * `$ make clean` — remove build artifacts (`*.o`, `*.map`, `*.bin`)

* Linking shared libraries
  * `-L<path>` — add a directory to the library search path
  * `-l<name>` — link against `lib<name>.so` (e.g., `-lpthread` for `libpthread.so`)
  * `LD_LIBRARY_PATH` — runtime search path for shared libraries

* For larger projects, consider CMake as an alternative build system

## Remote Debugging (GDB)
* QNX remote debugging architecture
  ```
  Host (Momentics IDE / GDB)
    ↓ TCP/IP or Serial
  Target (QNX)
    qconn (connection manager)
      ↓ spawn
    pdebug (debug agent)
      ↓ requires
    devc-pty (pseudo-terminal)
  ```

* Basic GDB workflow on Linux training VM
  ```
  $ gcc -g -o app.bin app.c          # compile with debug symbols
  $ gdb ./app.bin                     # start GDB
  (gdb) break main                    # set breakpoint
  (gdb) run                           # start program
  (gdb) next                          # step over
  (gdb) step                          # step into
  (gdb) print var                     # inspect variable
  (gdb) backtrace                     # show call stack
  (gdb) continue                      # resume execution
  ```

* Remote debugging commands
  ```
  (gdb) target remote <host>:<port>    # connect to remote target
  (gdb) monitor <command>              # send command to debug agent
  ```

* Core dump analysis
  ```
  $ gdb ./app.bin core                 # load core dump
  (gdb) backtrace                      # where did it crash?
  (gdb) info registers                 # register state at crash
  (gdb) list                           # source code context
  ```

## System Logging (slogger2)
* slogger2 is QNX's system logging framework — analogous to syslogd/`dmesg` on Linux

* Key components
  * **Buffer** — a kernel-managed ring buffer for log messages
  * **`slog2info`** — command-line tool to read and display log messages
  * **Client API** — `slog2_register()`, `slog2f()` to write messages from applications

* Basic usage
  ```
  $ slog2info                         # dump all log messages
  $ slog2info -b <buffer_name>        # filter by buffer name
  $ slog2info -f                      # follow (like tail -f)
  ```

* Integration pattern in application code
  ```c
  #include <sys/slog2.h>

  slog2_buffer_t buffer;
  slog2_register_t reg = {
      .buffer_name = "my_app",
      .num_buffers = 1,
      .verbosity_level = SLOG2_INFO,
  };
  slog2_register(&reg, &buffer);
  slog2f(buffer, 0, SLOG2_INFO, "Application started: pid=%d", getpid());
  ```

## Service-Oriented Architecture & vSomeIP

* **SOA concept:** Instead of monolithic applications, services are independent units that communicate over the network
  * Each service provides a well-defined interface
  * Clients discover and call services without tight coupling

* **vSomeIP** is an open-source implementation of SOME/IP (Scalable service-Oriented MiddlewarE over IP)
  * Standardized in AUTOSAR
  * Supports events, methods, and fields
  * Can run over UDP or TCP

* Key concepts
  * **Service ID** — unique identifier for a service
  * **Instance ID** — distinguishes multiple instances of the same service
  * **Method** — request/response call (like RPC)
  * **Event** — publisher/subscriber notification
  * **Eventgroup** — logical group of events

* Typical workflow
  1. Service provider registers a service with a Service ID and Instance ID
  2. Service consumer discovers the service (via local configuration or SD — Service Discovery)
  3. Consumer subscribes to events or calls methods
  4. Provider responds to method calls or publishes events

## Practice
* Build all project targets: `$ make all`
* Debug any sample application with GDB: `$ gdb ./spawner.bin`
* Add slogger2 logging to one of the sample applications (QNX target only)
