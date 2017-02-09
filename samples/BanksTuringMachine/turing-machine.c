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

// CONDITION NODE
struct cond_node_s * cn_new(turing_machine_t * owner, int on_what, int from, int to) {
  struct cond_node_s * self;
  self = calloc(1, sizeof(*self));
  self->on_what = 
    on_what ==  COND_ON_STATE ?
      COND_ON_STATE : COND_ON_INPUT;
  self->owner = owner;

  if(from < 0)
    self->from = 0;
  else
    self->from = from;
  switch(self->on_what) {
    case COND_ON_STATE:
      if(to < 0 || to >=  owner->reg_bit_size) 
        self->to = owner->reg_bit_size-1;
      else
        self->to = to;
      break;
    case COND_ON_INPUT:
      if(to < 0 || to >=  owner->inp_bit_size) 
        self->to = owner->inp_bit_size-1;
      else
        self->to = to;
      break;
  }
  self->to = to;
  return self;
}
