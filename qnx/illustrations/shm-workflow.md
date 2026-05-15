# Shared Memory Workflow
```mermaid
graph LR
    subgraph Host Process
        H1["shm_open(name, O_CREAT, mode)"]
        H2["ftruncate(fd, size)"]
        H3["mmap(..., MAP_SHARED, fd, 0)"]
        H4["read/write via pointer"]
        H5["munmap(ptr, size)"]
        H6["close(fd)"]
        H7["shm_unlink(name)"]
        H1 --> H2 --> H3 --> H4 --> H5 --> H6 --> H7
    end

    subgraph Guest Process
        G1["shm_open(name, O_RDWR)"]
        G2["mmap(..., MAP_SHARED, fd, 0)"]
        G3["read/write via pointer"]
        G4["munmap(ptr, size)"]
        G5["close(fd)"]
        G1 --> G2 --> G3 --> G4 --> G5
    end

    H3 -.->|"same physical pages"| G2
```
