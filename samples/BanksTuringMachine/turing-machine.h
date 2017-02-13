#ifndef TURING_MACHINE_H
#define TURING_MACHINE_H

#include "expr.h"
#include "uthash.h"

typedef struct turing_machine_s turing_machine_t;
typedef struct cond_node_s      cond_node_t;
typedef struct symbol_s         symbol_t;
typedef struct constant_s       constant_t;

struct symbol_s {
  int            id;
  const char *   name;
  int            const_id;
  UT_hash_handle hh;  
};



enum {MAX_CONSTANTS = 200};


struct turing_machine_s {
  const char *      name;
  int               reg_bit_size;
  int               inp_bit_size;

  /* this are the "named" states */
  struct symbol_s * states;
  int               n_states;

  /* this are the "named" inputs */
  struct symbol_s * inputs;
  int               n_inputs;


  /* constant pool */
  bitset_t  * constants_index;
  int         used_constants;
  bitset_t *  constant_pool[MAX_CONSTANTS];
};


void        tm_init_from_file(turing_machine_t * self,const char * filename);
void        tm_finalize(turing_machine_t * self);
void        tm_dump_states(turing_machine_t * self);
int         tm_add_state_label(turing_machine_t * self, const char * state_label);
void        tm_add_input_label(turing_machine_t * self, const char * input_label);
int         tm_get_symbol(turing_machine_t * self, const char * name);
int         tm_add_constant(turing_machine_t *, bitset_t *);
bitset_t *  tm_get_constant(turing_machine_t *, int idx);
#endif

