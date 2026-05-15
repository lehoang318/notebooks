# Signal Mask and Pending Signals
```mermaid
graph TD
    subgraph "Thread's Signal Mask"
        direction LR
        unblocked["Unblocked signals<br/>(can be delivered immediately)"]
        blocked["Blocked signals<br/>(stay pending until unblocked)"]
    end

    subgraph "Signal arrives"
        S["Signal"] --> K["Kernel"]
    end

    K --> ISM{"Is signal blocked<br/>in current mask?"}
    ISM -->|"No (unblocked)"| DEL["Deliver now"]
    ISM -->|"Yes (blocked)"| PEND["Add to pending set"]

    DEL --> H{"Handler installed?"}
    H -->|"Yes"| HAND["Execute handler<br/>(sigaction/signal)"]
    H -->|"No"| DEF["Execute default action<br/>(usually terminate)"]

    PEND -->|"When sigprocmask<br/>unblocks the signal"| DEL

    subgraph "sigprocmask API"
        SP["sigprocmask(SIG_BLOCK, &new_set, &old_set)<br/>sigprocmask(SIG_UNBLOCK, &new_set, &old_set)<br/>sigprocmask(SIG_SETMASK, &new_set, &old_set)"]
    end
```
