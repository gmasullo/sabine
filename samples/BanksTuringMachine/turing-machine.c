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

void tm_add_input_label(turing_machine_t * self, const char * label) {
  struct symbol_s * input;

  input = calloc(1,sizeof(*input));

  input->name = label;
  input->id = self->n_inputs++;
  //printf("Adding input '%s', id: %d\n",
  //    input->name,input->id);

  HASH_ADD_KEYPTR( hh, self->inputs, input->name, strlen(input->name), input );
}

void tm_add_state_label(turing_machine_t * self, const char * state_label) {
  struct symbol_s * state, * tmp;

  state = calloc(1,sizeof(*state));

  state->name = state_label;
  state->id = self->n_states++;
  //printf("Adding state '%s', id: %d\n",
  //    state->name,state->id);

  HASH_ADD_KEYPTR( hh, self->states, state->name, strlen(state->name), state );
}

void tm_finalize(turing_machine_t * self) {
  struct symbol_s * symb, * tmp;
  printf("Machine:\n");
  printf("Name          : '%s'\n",self->name);
  printf("Register size : %d\n",self->reg_bit_size);
  printf("Named States  : %d\n",self->n_states);
//  HASH_ITER(hh, self->states, symb, tmp) {
//    printf("  - '%s'=%d\n",symb->name,symb->id);
//  }
}

void tm_init_from_file(turing_machine_t * self, const char * filename) {
  tm_init(self);
  int oo=parse_file(filename,self);
  printf("----->%d\n",oo);
  tm_finalize(self);
}

