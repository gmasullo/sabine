#include <string.h>
#include <stdio.h>
#include <limits.h>
#include <assert.h>
#include "parser.h"
#include "turing-machine.h"



/*
generate(T) =
 	if T is a leaf write ``load top(), T''
 	if T is an internal node with children l and r then
 	if regs(r) = 0 then { generate(l); write ``op top(), r'' }
 	if regs(l ) > = regs(r)
 	then {	generate(l)
 	 	R := pop()
 	 	generate(r)
 	 	write ``op R, top()''
 	 	push(R) }
 	if regs(l ) < regs(r)
 	then {	swap the top two elements of the stack
 	 	generate(r)
 	 	R := pop()
 	 	generate(l)
 	 	write ``op top(), R''
 	 	push(R)
 	 	swap the top two elements of the stack }
*/


void tm_init(turing_machine_t * self) {
  bzero(self,sizeof(*self));
	int i;
	for(i=1;i<=NUM_REGISTERS;i++) {
		tm_push_register(self,NUM_REGISTERS-i);
	}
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
  int ent_idx = ++self->used_entries;

  assert(ent_idx < MAX_ENTRIES);

  self->entries[ent_idx].oper_first_indx = 
    self->entries[ent_idx-1].oper_first_indx + 
    self->entries[ent_idx-1].oper_number;
  self->entries[ent_idx].oper_number = 0;

  self->entries[ent_idx].cond_first_indx = 
    self->entries[ent_idx-1].cond_first_indx + 
    self->entries[ent_idx-1].cond_number;
  self->entries[ent_idx].cond_number = 0;

#if 0
  printf("NEW ENTRY -->  "); tm_print_entry(self,ent_idx);
  printf("So far: operations: %d, conditions: %d\n",
      self->used_operations,
      self->used_conditions);
  printf("-------------------------------\n\n");
#endif
}

void  tm_add_operation(turing_machine_t * self, uint8_t op, target_t res, target_t left, target_t rite) {
  if(op !=  tm_op_assign) {
    printf("  - Add operation to entry (ops: %d): ",self->used_operations); tm_print_entry(self,self->used_entries);
    printf("  -- adding operation %d\n",op);
  }

  int oper_idx =  self->entries[self->used_entries].oper_first_indx + 
                  self->entries[self->used_entries].oper_number++;
  assert(self->used_operations < MAX_OPERATIONS);

  
  assert(oper_idx == self->used_operations);
  self->used_operations++;

  self->operations[oper_idx].op = op;
  self->operations[oper_idx].result = res;
  self->operations[oper_idx].left = left;
  self->operations[oper_idx].rite = rite;

}

void tm_add_condition(turing_machine_t * self, target_t left, target_t rite, void * data) {
  //printf("Add condition to entry (conds: %d): ",self->used_conditions); tm_print_entry(self,self->used_entries);
  int cond_idx =  self->entries[self->used_entries].cond_first_indx + 
                  self->entries[self->used_entries].cond_number++;
  assert(self->used_conditions < MAX_CONDITIONS);

  assert(cond_idx == self->used_conditions);

  self->used_conditions++;

  self->conditions[cond_idx].left = left;
  self->conditions[cond_idx].rite = rite;
}

void  tm_print_entry(turing_machine_t * self, int entry) {
  assert(entry <= self->used_entries);
  printf("Entry %d: conditions=%d (first: %d), operations=%d (first: %d)\n",entry,
      self->entries[entry].cond_number, self->entries[entry].cond_first_indx,
      self->entries[entry].oper_number, self->entries[entry].oper_first_indx);

}

void tm_push_register(turing_machine_t * self, int reg) {
  assert(reg >= 0 && reg < NUM_REGISTERS);
	self->alloc_reg_stack[self->alloc_reg_ptr++] = reg;
	printf("@@ PUSHING REG: %d\n",reg);
}

int tm_pop_register(turing_machine_t * self) {
	int reg= self->alloc_reg_stack[--self->alloc_reg_ptr];
	printf("@@ POP REG: %d\n",reg);
	return reg;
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


void tm_print_condition(turing_machine_t * self, int i) {
  assert(i>=0 && i<self->used_conditions);
  printf("[%03x] condition: left: ",i); tgt_print(self->conditions[i].left);
  printf("  rite: "); tgt_print(self->conditions[i].rite);

}

void tm_print_operation(turing_machine_t * self, int i) {
  assert(i>=0 && i<self->used_operations);
  printf("[%03x] opcode: %02x ",
      i,self->operations[i].op); 

  switch(self->operations[i].op) {
    case tm_op_and: printf("'and' "); break;
    case tm_op_or: printf("'or' "); break;
    case tm_op_assign: printf("'assign' "); break;
  }

  printf("- result ");
  tgt_print(self->operations[i].result);

  printf(" <- ");
  tgt_print(self->operations[i].left); 
  if(self->operations[i].rite != TGT_INVALID) {
    printf(","); tgt_print(self->operations[i].rite);
  }
}

void  tm_dump_machine(turing_machine_t * self) {
  printf("Machine: '%s'\n",self->name);

  // print named states
  // print names inputs

  printf("TABLE:\n");
  int i,j;
  int first_j,last_j;
  for(i=0;i<self->used_entries;i++) {
    printf("[%02d] # conds: %d, # opers: %d\n",i,
        self->entries[i].cond_number,
        self->entries[i].oper_number);
    printf("  CONDITIONS:\n");
    first_j = self->entries[i].cond_first_indx;
    last_j = self->entries[i].cond_first_indx + self->entries[i].cond_number;
    for(j=first_j;j<last_j;j++)  {
      printf("    "); tm_print_condition(self,j); printf("\n");
    }

    printf("  OPERATIONS::\n");
    first_j = self->entries[i].oper_first_indx;
    last_j = self->entries[i].oper_first_indx + self->entries[i].oper_number;
    for(j=first_j;j<last_j;j++)  {
      printf("    "); tm_print_operation(self,j); printf("\n");
    }
  }

}
