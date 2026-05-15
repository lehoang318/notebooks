TARGETS = sys_info process_info memory threads sync deadlock signal_demo spawner named_sem prio_inherit phys_mem
all: $(TARGETS)

sys_info: sys_info.c
	gcc -Wall -c sys_info.c
	gcc -o sys_info.bin sys_info.o

process_info: process_info.c
	gcc -Wall -c process_info.c
	gcc -o process_info.bin process_info.o

memory: memory.c
	gcc -Wall -g -c memory.c
	gcc -o memory.bin memory.o

threads: tmain.c tchild.c common.c
	gcc -Wall -g -D _GNU_SOURCE -c tmain.c tchild.c common.c
	gcc -o threads.bin tmain.o tchild.o common.o -lpthread

sync: sync.c
	gcc -Wall -g -D _GNU_SOURCE -c sync.c
	gcc -o sync.bin sync.o -lpthread

deadlock: deadlock.c
	gcc -Wall -g -D _GNU_SOURCE -c deadlock.c common.c
	gcc -o deadlock.bin deadlock.o common.o -lpthread

signal_demo: signal_demo.c
	gcc -Wall -g -c signal_demo.c
	gcc -o signal_demo.bin signal_demo.o

spawner: spawner.c
	gcc -Wall -g -c spawner.c
	gcc -o spawner.bin spawner.o

named_sem: named_sem.c
	gcc -Wall -g -c named_sem.c
	gcc -o named_sem.bin named_sem.o -lpthread

prio_inherit: prio_inherit.c
	gcc -Wall -g -c prio_inherit.c
	gcc -o prio_inherit.bin prio_inherit.o -lpthread

phys_mem: phys_mem.c
	gcc -Wall -g -c phys_mem.c
	gcc -o phys_mem.bin phys_mem.o

clean:
	rm -f *.o *.map *.bin
