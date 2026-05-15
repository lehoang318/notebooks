#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

#define DEMO_SIZE 4096

int main(void) {
    printf("**mmap for physical/peripheral memory access**\n\n");

    printf("This demonstrates how mmap() maps a device file into a process's\n");
    printf("address space — the same mechanism used to access peripheral registers.\n\n");

    printf("On QNX / embedded Linux:\n");
    printf("  int fd = open(\"/dev/mem\", O_RDWR);\n");
    printf("  void *regs = mmap(NULL, page_size, PROT_READ | PROT_WRITE,\n");
    printf("                    MAP_SHARED, fd, phys_addr);\n");
    printf("  // Access registers via 'regs' pointer\n");
    printf("  munmap(regs, page_size);\n");
    printf("  close(fd);\n\n");

    printf("===== Demo: mmap a temporary file =====\n\n");

    int fd = open("/tmp/mmap_demo.bin", O_CREAT | O_RDWR, S_IRUSR | S_IWUSR);
    if (fd == -1) {
        perror("open");
        return 1;
    }

    if (ftruncate(fd, DEMO_SIZE) == -1) {
        perror("ftruncate");
        close(fd);
        return 1;
    }

    void *mapped = mmap(NULL, DEMO_SIZE, PROT_READ | PROT_WRITE,
                        MAP_SHARED, fd, 0);
    if (mapped == MAP_FAILED) {
        perror("mmap");
        close(fd);
        return 1;
    }

    close(fd);  // file can be closed after mmap; mapping stays valid

    printf("Mapped %d bytes at %p\n", DEMO_SIZE, mapped);

    memset(mapped, 0xAB, 32);
    printf("Wrote 0xAB to first 32 bytes.\n");

    unsigned char *buf = (unsigned char *)mapped;
    printf("First 16 bytes: ");
    for (int i = 0; i < 16; i++) {
        printf("%02X ", buf[i]);
    }
    printf("\n");

    munmap(mapped, DEMO_SIZE);
    printf("Unmapped.\n");

    unlink("/tmp/mmap_demo.bin");
    printf("Cleaned up.\n");

    return 0;
}
