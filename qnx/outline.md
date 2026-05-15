# QNX Training
* Purpose
  * To help the team minimize their adaptation time when switching from AUTOSAR/Baremetal to QNX

* Goals
  * Team members are able to independently program and debug basic applications

* Objectives
  * To provide information about
    * Development environment (tools, frameworks)
    * Basic concepts
      * File system
      * Memory Management
      * Processes and Threads
      * Inter-Process Communication
      * SOA & vSomeIP
    * Official support resources
  * To provide practical experience with the basic concepts

## Session 1: Environment, File System, Shell
* [Session 1](./session-01.md)
* Training environment
* File system
* Shell / Command Interpreter
* Shared libraries
* Sample application: system info reader
* Practice: process info viewer

## Session 2: Memory, Processes, Time, QNX Architecture
* [Session 2](./session-02.md)
* Memory management (virtual vs physical, mmap)
* Process lifecycle (spawn, terminate, wait, zombies, abilities)
* QNX microkernel architecture
* System limits
* Time APIs (CLOCK_MONOTONIC, CLOCK_REALTIME, NTP)
* Sample application: memory inspector
* Practice: process lifecycle inspector

## Session 3: Threading & Synchronization
* [Session 3](./session-03.md)
* Thread creation, lifecycle, attributes
* Scheduling priority and policies
* Mutexes, priority inheritance, deadlock
* Semaphores (unnamed, named)
* Atomic operations, lock-free synchronization
* Sample applications: threads, sync, deadlock, named_sem, prio_inherit
* Practice: thread-safe shared memory

## Session 4: Signals, Shared Memory IPC, Sockets
* [Session 4](./session-04.md)
* Signals (send, catch, block, detect)
* Shared memory IPC
* Socket IPC (UDP, TCP)
* Byte-order conversion
* Sample applications: signal_demo, deadlock, named_sem
* Practice: UDP echo server

## Session 5: Build System, Debugging, Logging, vSomeIP
* [Session 5](./session-05.md)
* Build system (Makefile)
* Remote debugging (GDB)
* System logging (slogger2)
* Service-Oriented Architecture & vSomeIP
* Practice: build and debug a sample app
