#ifndef TURING_MACHINE_H
#define TURING_MACHINE_H

typedef struct turing_machine_s turing_machine_t;

struct turing_machine_s {
  const char * name;
  int          state_bit_size;
};

#endif

