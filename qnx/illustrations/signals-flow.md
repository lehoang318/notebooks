# Signal Flow
```mermaid
sequenceDiagram
    participant A as Process A
    participant K as Kernel
    participant B as Process B

    A->>K: kill(pid, SIGUSR1)
    K->>K: Mark signal as pending on process B
    K->>K: B is scheduled → deliver signal
    alt Signal has a handler (sigaction)
        K->>B: Execute handler function
        B->>B: Handler runs
        B->>K: Handler returns
        K->>B: Resume execution
    else Default action (terminate)
        K->>B: Terminate process
        K->>A: wake up waitpid → WIFSIGNALED
    else Signal is blocked (sigprocmask)
        K->>K: Keep signal pending
        Note over K: Signal remains pending until unblocked
    end
```
