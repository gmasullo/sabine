#ifndef EXPRESSION_H
#define EXPRESSION_H

#include "expr.h"
#include "turing-machine.h"

typedef struct turing_machine_s turing_machine_t;

typedef struct entry_heap_s      e_heap_t;
typedef struct op_s              op_t;
typedef struct cond_s            cond_t;
typedef struct entry_s           entry_t;


e_heap_t * expr_new_heap();
void       expr_destroy_heap(e_heap_t*);


/* creating operations */
op_t *     expr_new_target(e_heap_t*,target_t);
op_t *     expr_new_binary_op(e_heap_t*,int op, op_t*,op_t*);

/* creating conditions */
cond_t *   expr_new_cond(e_heap_t*,target_t,op_t*);

/* begin/end entries 
   when an entry is "beginned", is it pushed into a stack and become
   the current entry.
   all added operations and conditions are added to the current entry.

   when an entry is "ended", it is pulled from the stack and become
   a "permanent" entry.
 */
entry_t * expr_new_simple_entry(e_heap_t*);
entry_t * expr_begin_compound_entry(e_heap_t*);
entry_t * expr_begin_lookup_entry(e_heap_t*,int n_entries);
entry_t * expr_end_entry(e_heap_t*,entry_t*);

void      expr_add_condition(e_heap_t*,cond_t*);
void      expr_add_operation(e_heap_t*,op_t*);
void      expr_add_entry(e_heap_t*,entry_t *);


void      expr_compile_table(e_heap_t*,turing_machine_t*);


#endif
