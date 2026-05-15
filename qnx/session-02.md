# QNX - Session 2
* [Memory Management](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/memory_MEMMGT_.html)
  * Memory layout for a typical process

    <img src="https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/images/procaddr.svg" width="50%" height="50%">

    * Heap & dynamic memory allocation
    * Stack (each thread has a separate stack)
    * Shared objects
    * Shared libraries

  * Cross processes memory access?
    ```
    $ cd samples
    $ make clean
    $ make memory
    $ setarch $(uname -m) -R ./memory
    ```

  * Virtual memory

    <img src="https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/images/virtual_memory.svg" width="75%" height="75%">

    * [Memory Management Unit](https://developer.arm.com/documentation/101811/0104/The-Memory-Management-Unit--MMU-)

    * [Mapping Virtual-Physical](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/m/mmap.html)
      * [phys_mem](./samples/phys_mem.c): `mmap()` for memory-mapped I/O demonstration
        * `$ make phys_mem`
        * `$ ./phys_mem.bin`
      
      => How to access peripherals' registers?

* Processes
  * [Definitions](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/overview_Definitions.html)
    > A thread is a single flow of execution or control.

    > A process is a collection of resources shared by one or more threads

    > Each process lives in its own protected memory space. (QNX/An application as a set of processes)

  * [How do we create/spawn a process?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.getting_started/topic/s1_procs_Starting_a_process.html)
    * **Proposed Recommendation:** Use `posix_spawn()` over `fork()` + `exec()` for better control over child process attributes

  * [When will processes be terminated?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/process_PROCTERM.html)

  * [How do we detect the termination of a process/ process group?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/process_PROCDETECTTERM.html)
    * Why do we care? => **[Safety] Fault detection & reaction**
      * Crashed
      * Hang/Freeze

    * How did the process terminate?
      * What did happen to the process' resources
      * **Exit Code/Termination Status**
        * [Programming] [Status Macros](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/w/wait.html#wait__StatusMacros)
        * [Shell Script] `$?`

    * `waitpid(pid, &status, WNOHANG)`

  * What will happen if a child process terminates before its parent does?
    * `posix_spawn()` & `POSIX_SPAWN_NOZOMBIE`

  * process's ability
    * https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/p/procmgr_ability.html
    * https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/process_Privileges.html

* [Time](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/timing_Time_functions.html)
  * `CLOCK_MONOTONIC`: a monotonic count of nanoseconds since system boot, unaffected by wall-clock adjustments
  * `CLOCK_REALTIME`: the current calendar time/wall-clock (seconds since the Unix Epoch, 00:00:00 January 1, 1970)
  * `Local time = CLOCK_REALTIME + Offset (depends on time zone & dst)`
  * [Execution times for processes and threads](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/timing_execution_times.html)
  * Notes
    * `CLOCK_REALTIME` could be adjusted at runtime! => should not be used for profiling purposes!
    * "The OS actually just counts time since booting" => `Wall-clock time = Monotonic time + Offset`
    * [Network Time Protocol](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/n/ntpd.html)
    * Timestamps & Security: preventing Replay Attacks, ensuring Data Integrity, ...

* [QNX OS Architecture](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/intro_MICROKERNELARCH.html)

  ![High-level](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/images/arch_micro.svg)

  * Microkernel (`procnto` system process)
    * Process, Thread & Signals management
    * Scheduling & Synchronization services
    * Memory management
    * Message-passing services
    * Timer services

  * All OS services, except those provided by the mandatory microkernel/process manager module (procnto), are handled via standard processes
    * Filesystem managers
    * Character device managers
    * Native network manager
    * TCP/IP

    > System processes are essentially indistinguishable from any user-written program—they use the same public API and kernel services available to any (suitably privileged) user process.
  
  * [Understanding System Limits](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.user_guide/topic/limits.html)
    * [How do we get/set the limit on a system resource?](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/p/prlimit.html)

## Sample Application
* [spawner](./samples/spawner.c) — process spawning with `posix_spawn()`, exit code reporting, zombie avoidance
  * `$ make spawner`
  * `$ ./spawner.bin`
