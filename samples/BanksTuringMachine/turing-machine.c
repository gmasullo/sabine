#include <string.h>
#include <stdio.h>
#include <limits.h>
#include "parser.h"
#include "turing-machine.h"


#define BITMASK(b) (1 << ((b) % CHAR_BIT))
#define BITSLOT(b) ((b) / CHAR_BIT)
#define BITSET(a, b) ((a)[BITSLOT(b)] |= BITMASK(b))
#define BITCLEAR(a, b) ((a)[BITSLOT(b)] &= ~BITMASK(b))
#define BITTEST(a, b) ((a)[BITSLOT(b)] & BITMASK(b))
#define BITNSLOTS(nb) ((nb + CHAR_BIT - 1) / CHAR_BIT)


void tm_init(turing_machine_t * self) {
  bzero(self,sizeof(*self));
}

void tm_dump_states(turing_machine_t * self) {
  struct symbol_s * symb, * tmp;
  HASH_ITER(hh, self->states, symb, tmp) {
    printf("  - '%s'=%d\n",symb->name,symb->id);
  }
}

void tm_finalize(turing_machine_t * self) {
  struct symbol_s * symb, * tmp;
  printf("Machine:\n");
  printf("Name: '%s'\n",self->name);
  printf("States:\n");
  HASH_ITER(hh, self->states, symb, tmp) {
    printf("  - '%s'=%d\n",symb->name,symb->id);
  }
}

void tm_init_from_file(turing_machine_t * self, const char * filename) {
  tm_init(self);
  parse_file(filename,self);
  tm_finalize(self);
}

