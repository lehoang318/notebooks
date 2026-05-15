# Shared Memory File
```mermaid
graph TB
    subgraph "Process A (Host) Virtual Address Space"
        A["Heap<br/>Stack<br/>..." ]
        A_SHM["Shared Memory Mapping<br/>0xA0000000 - 0xA0001000"]
    end

    subgraph "Process B (Guest) Virtual Address Space"
        B["Heap<br/>Stack<br/>..." ]
        B_SHM["Shared Memory Mapping<br/>0xB0000000 - 0xB0001000"]
    end

    subgraph "Kernel"
        A_SHM -->|"mmap MAP_SHARED<br/>same physical page"| PHYS["Physical RAM Page"]
        B_SHM --> PHYS

        subgraph "shm_open backing file"
            SHM_FILE["/dev/shm/my_shm_name<br/>(kernel-managed file-like object)"]
            SHM_FILE -.->|"backed by"| PHYS
        end
    end

    note["On QNX, shm_open objects live in the<br/>process manager's pathname namespace<br/>and are not visible as regular files<br/>in the filesystem."]
```
