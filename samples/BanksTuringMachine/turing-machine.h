#ifndef TURING_MACHINE_H
#define TURING_MACHINE_H

#include "uthash.h"
struct symbol_s {
  int            id;
  const char *   name;

  UT_hash_handle hh;  
};
typedef struct turing_machine_s turing_machine_t;



enum { 
  TM_FLAG_HALTING = 0x01

};

struct turing_machine_s {
  const char *      name;
  int               reg_bit_size;

  /* this are the "named" states */
  struct symbol_s * states;
  int               n_states;

  /* this are the "named" inputs */
  struct symbol_s * inputs;
  int               n_inputs;
};


void tm_init_from_file(turing_machine_t * self,const char * filename);
void tm_finalize(turing_machine_t * self);
void tm_dump_states(turing_machine_t * self);
void tm_add_state_label(turing_machine_t * self, const char * state_label);
void tm_add_input_label(turing_machine_t * self, const char * input_label);
#endif

