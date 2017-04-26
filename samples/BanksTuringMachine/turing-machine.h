#ifndef TURING_MACHINE_H
#define TURING_MACHINE_H

#include "expr.h"
#include "uthash.h"
#include "tape-device.h"
#include "constant-pool.h"

#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>


enum {
  ERR_WRONG_OPERANDS_SIZE = -1,
};

typedef struct turing_machine_s turing_machine_t;
typedef struct cond_node_s      cond_node_t;
typedef struct symbol_s         symbol_t;
typedef struct callback_s       callback_t;

struct symbol_s {
  int            id;
  const char *   name;
  int            const_id;
  UT_hash_handle hh;  
};

struct alias_s {
  const char *   name;
  target_t       target;
  UT_hash_handle hh;  
};

struct callback_s {
  const char *  name;
  const char *  code;
  int           id;
  UT_hash_handle hh;  
};

enum {
  MAX_CONSTANTS = 200,
  NUM_REGISTERS = 20,
  // special registers (are disabled if 'pure' turing machine is enabled)
    REG_FIRST_SPECIAL_REG = NUM_REGISTERS,
    REG_HEAD_POSITION = NUM_REGISTERS,
    REG_LAST_SPECIAL_REG = NUM_REGISTERS,

  MAX_ENTRIES = 1024,
  MAX_OPERATIONS = 10*1024,
  MAX_CONDITIONS = 1024,
  MAX_CALLBACKS  = 1024,
  ENT_MAX_DEPTH  = 10
};

// TODO: find a way to define the correct
// number of bits for this register
#define TGT_REG_HEAD_POSITION(_tm,_tgt) \
    TGT_INIT(_tgt,TGT_VALUE_KIND_REG, REG_HEAD_POSITION,0,15)

enum {
  trace_none = 0,
  trace_normal,
  trace_verbose
};

enum {
  tm_op_callback_execute,
  tm_op_assign,
  tm_op_not,
  tm_op_and,
  tm_op_or,
  tm_op_logical_or,
  tm_op_logical_and,
  tm_op_xor,
  tm_op_plus,
  tm_op_minus,
  tm_op_move_left,
  tm_op_move_rite,
  tm_op_arith_sl,
  tm_op_arith_sr,
  tm_op_write_at,
  tm_op_read_at,
  tm_op_extend_signed,
  tm_op_extend,
  tm_op_compose,
  tm_op_lt,
  tm_op_lte,
  tm_op_gt,
  tm_op_gte,
  tm_op_eq,
  tm_op_not_eq,
};

struct turing_machine_s {
  const char *      name;
  int               sta_bit_size;
  int               inp_bit_size;

  int               trace_level;

  /* these are aliases (i.e. subpart of state either input) */
  struct alias_s *  aliases;
  int               n_aliases;

  callback_t *      callbacks;
  callback_t *      callbacks_vec[MAX_CALLBACKS];
  int               n_callbacks;


  /* these are the "named" states */
  struct symbol_s * states;
  int               n_states;

  /* these are the "named" inputs */
  struct symbol_s * inputs;
  int               n_inputs;

  /* constant pool */
  constant_pool_t constant_pool;

  /* state */
  bitset_t * state;

  /* registers */
  struct {
    int size;
    uint64_t value;
  } registers[NUM_REGISTERS];


  /* 
  register allocator stack

  this is only used during loading of the machine
  i found no better place, even if i don't like
  it to be here

  */
  uint64_t    alloc_reg_stack[NUM_REGISTERS];
  uint64_t    alloc_reg_ptr;

  

  /* entry type */
  enum {
    et_normal = 0,
    et_macro,
    et_switch,
    et_goto,
  };

  /* transition table */
  struct {
    int level;
    uint8_t type;

    const char * descr;

    /* the following 
       should go into a union (together) */

    /* 1st part of union */
    int cond_first_indx;
    int cond_number;
    int oper_first_indx;
    int oper_number;

    /* 2nd part of union */
    int * part_indices;
    int   parts;
    target_t var;


  } entries[MAX_ENTRIES];
  int used_entries;
  int entry_stck_ptr;
  int entry_stck[ENT_MAX_DEPTH];

  struct {
    target_t left;
    target_t rite;
  } conditions[MAX_CONDITIONS];
  int used_conditions;

  struct {
    uint8_t  op;
    target_t result;
    target_t left;
    target_t rite;
  } operations[MAX_OPERATIONS];
  int used_operations;

  struct {
    uint8_t  op;
    target_t result;
    target_t left;
    target_t rite;
  } op_stack[MAX_OPERATIONS];
  int op_stack_ptr;


  tape_device_t * tape;

  lua_State * lua;

  uint8_t  callbacks_enabled;


  // runtime info
  int      halted;
  uint64_t n_steps;
  int      executed_entry;


  // load time info
  /* this is only used during loading of the machine
  i found no better place, even if i don't like
  it to be here */

  /* 
  target compose stack
  */
  uint64_t    target_stack[NUM_REGISTERS];
  uint64_t    target_stack_ptr;

  /* 
  switch stmts stack
  */
  int         switch_stmts[ENT_MAX_DEPTH];
  int         switch_stmts_ptr;


  // options
  struct {
    const char * tape_type;
  } options;
};

void        tm_init_from_file(turing_machine_t * self,const char * filename);
void        tm_finalize(turing_machine_t * self);
void        tm_dump_states(turing_machine_t * self);

int         tm_add_state_label(turing_machine_t * self, const char * state_label);
void        tm_add_input_label(turing_machine_t * self, const char * input_label);
int         tm_add_alias(turing_machine_t * self, const char * name, target_t tgt);
int         tm_add_callback(turing_machine_t * self, const char * name, const char * code);

int         tm_get_symbol(turing_machine_t * self, const char * name);
target_t    tm_get_alias(turing_machine_t * self, const char * name);
int         tm_find_callback(turing_machine_t * self, const char * name);


int         tm_add_constant(turing_machine_t *, bitset_t *);
bitset_t *  tm_get_constant(turing_machine_t *, int idx);

void        tm_dump_machine(turing_machine_t *);
//int         tm_execute_step(turing_machine_t * self);
int         tm_run(turing_machine_t * self,uint64_t max_steps);

/* debug output functions */
void        tm_print_entry(turing_machine_t *, int entry);
void        tm_print_target(turing_machine_t * self, int target);
void        tm_print_operation(turing_machine_t * self, int i);
void        tm_print_condition(turing_machine_t * self, int i);

/* the following functions are meant to be used only when the turing machine
   is being constructed:
*/
int         tm_alloc_register(turing_machine_t *);
void        tm_free_register(turing_machine_t *, int n);

void        tm_table_close_entry(turing_machine_t *, const char * descr);
void        tm_push_entry(turing_machine_t *);
void        tm_pop_entry(turing_machine_t *);
void        tm_add_condition(turing_machine_t *, target_t left, target_t rite, void *);

target_t    tm_add_operation_tree_node(turing_machine_t *, uint8_t op, target_t left, target_t rite);
void        tm_add_head_move(turing_machine_t * self, int op);
void        tm_add_callback_execute(turing_machine_t * self, int id);

int         tm_compile_operation_tree(turing_machine_t * self, int assign_operator,target_t assignee, target_t rite);
int         tm_compile_operation_tree_result_from_stack(turing_machine_t * self, int start, target_t value);
target_t    tm_compile_operation_tree_and_get_result(turing_machine_t * self, target_t expr);

int         tm_compile_operation_begin_switch(turing_machine_t * self, target_t var);
void        tm_compile_operation_end_switch(turing_machine_t * self);
int         tm_compile_operation_add_to_switch(turing_machine_t * self, target_t _const);



#endif

