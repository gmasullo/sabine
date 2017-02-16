#include <string.h>
#include <stdio.h>
#include <limits.h>
#include <assert.h>
#include "parser.h"
#include "turing-machine.h"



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

  bitset_t * bs = bs_new_from_uint((unsigned)input->id);
  int const_id =  tm_add_constant(self, bs);

  input->const_id = const_id;

#if 0
  printf("Defined Input: '%s'  recorded at const_id %d - value: %04x, bitset: ",input->name,input->const_id,input->id);
  bs_print(bs);
  printf("\n");
#endif

  HASH_ADD_KEYPTR( hh, self->inputs, input->name, strlen(input->name), input );
}

int tm_add_state_label(turing_machine_t * self, const char * state_label) {
  struct symbol_s * state, * tmp;

  symbol_t * symbol = 0;
  HASH_FIND_STR( self->states, state_label, symbol);
  if(symbol!=0) {
    printf("ERROR: Label '%s' already used\n",state_label);
    exit(1);
  }

  state = calloc(1,sizeof(*state));

  state->name = state_label;
  state->id = self->n_states++;

  bitset_t * bs = bs_new_from_uint((unsigned)state->id);
  int const_id =  tm_add_constant(self, bs);

  state->const_id = const_id;

#if 0
  printf("Defined State: '%s'  recorded at const_id %d - value: %04x, bitset: ",state->name,state->const_id,state->id);
  bs_print(bs);
  printf("\n");
#endif

  HASH_ADD_KEYPTR( hh, self->states, state->name, strlen(state->name), state );
  return state->id;
}

void tm_finalize(turing_machine_t * self) {
#if 0
  struct symbol_s * symb, * tmp;
  printf("Machine:\n");
  printf("Name          : '%s'\n",self->name);
  printf("Register size : %d\n",self->reg_bit_size);
  printf("Input size : %d\n",self->inp_bit_size);
  printf("Named States  : %d\n",self->n_states);
  int i;
  for(i=0; i<self->used_entries; i++) {
    printf("CONDITION --");
    printf("  LEFT: "); tgt_print(self->table[i].left);
    printf(" RITE: "); tgt_print(self->table[i].rite);
    printf("\n");
  }
//  HASH_ITER(hh, self->states, symb, tmp) {
//    printf("  - '%s'=%d\n",symb->name,symb->id);
//  }
#endif
}

void tm_init_from_file(turing_machine_t * self, const char * filename) {
  tm_init(self);
  int oo=parse_file(filename,self);
  printf("----->%d\n",oo);
  tm_finalize(self);
}

int tm_get_symbol(turing_machine_t * self, const char * name) {
  symbol_t * symbol;
  HASH_FIND_STR( self->states, name, symbol);

  if(symbol != 0) {
    return symbol->const_id;
  }

  HASH_FIND_STR( self->inputs, name, symbol);
  if(symbol != 0) {
    return symbol->const_id;
  }

  return -1;
}

int tm_add_constant(turing_machine_t * self, bitset_t * value) {
  // TODO: add code to find if the constant is arealdz defined
  int id = self->used_constants++;
  // TODO: check if maximum number has reached before inserting into the array
  self->constant_pool[id] = value;
  HASH_ADD_KEYPTR( hh, self->constants_index, value->data, value->alloc_size, value );
  return id;
}

bitset_t *  tm_get_constant(turing_machine_t * self, int idx) {
  assert(idx>=0 && idx<self->used_constants);
  return self->constant_pool[idx];
}

void tm_table_close_entry(turing_machine_t * self) {

}

void  tm_add_operation(turing_machine_t * self, uint8_t op, target_t res, target_t left, target_t rite) {
}

void tm_add_condition(turing_machine_t * self, target_t left, target_t rite, void * data) {
}

void  tm_print_entry(turing_machine_t * self, int entry) {
}
int  tm_get_n_conditions(turing_machine_t * self) {
  return 0;
}

int tm_alloc_register(turing_machine_t * self) {
  assert(NUM_REGISTERS==4);

  if((self->allocated_registers & 0x1)  == 0) {
    self->allocated_registers |= 1;
    return 0;
  }

  if((self->allocated_registers & 0x2)  == 0) {
    self->allocated_registers |= 2;
    return 1;
  }

  if((self->allocated_registers & 0x4)  == 0) {
    self->allocated_registers |= 4;
    return 2;
  }

  if((self->allocated_registers & 0x8)  == 0) {
    self->allocated_registers |= 8;
    return 2;
  }
  assert(0 && "Four registers are too low to handle this machine");
}

void tm_free_register(turing_machine_t * self, int n) {
  assert(NUM_REGISTERS==4);
  assert(n>=0 && n<NUM_REGISTERS);
  unsigned int mask = ~(1 << n);
  self->allocated_registers &= mask;
}

void tm_print_target(turing_machine_t * self, int target) {
  int idx;
  if(target == TGT_INVALID) {
    printf("TGT_INVALID\n");
    return;
  }
  tgt_print(target); printf(" '");
  idx = TGT_READ_INDX(target);
  switch(TGT_READ_KIND(target)) {
    case TGT_VALUE_KIND_REG:
      assert(idx < NUM_REGISTERS);
      bs_print(self->registers[idx]);
      break;
    case TGT_VALUE_KIND_CON:
      assert(idx < self->used_constants);
      bs_print(self->constant_pool[idx]);
      break;

    case TGT_VALUE_KIND_STA:
      bs_print(self->state);
      break;

    case TGT_VALUE_KIND_INP:
      break;
  }
  printf("'\n");
}


void tm_print_operation(turing_machine_t * self, int i) {
  printf("[%03x] opcode: %02x - result ",i,self->operations[i].op); tgt_print(self->operations[i].result);
  printf(" <- ");
  tgt_print(self->operations[i].left); 
  if(self->operations[i].rite != TGT_INVALID) {
    printf(","); tgt_print(self->operations[i].rite);
  }
  printf("\n");
}

void tm_print_raw_tables(turing_machine_t * self) {
}

