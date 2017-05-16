#ifndef EXPRESSION_H
#define EXPRESSION_H

#include "expr.h"
#include "turing-machine.h"

typedef struct turing_machine_s turing_machine_t;

typedef struct entry_heap_s      e_heap_t;
typedef struct op_s              op_t;
typedef struct op_list_s         op_list_t;
typedef struct cond_s            cond_t;
typedef struct entry_s           entry_t;
typedef struct cond_list_s       cond_list_t;


e_heap_t * expr_new_heap();
void       expr_destroy_heap(e_heap_t*);


/* creating operations */
op_t *     expr_new_target(e_heap_t*,target_t);
op_t *     expr_new_binary_op(e_heap_t*,int op, op_t*,op_t*);

op_list_t * expr_new_op_list(e_heap_t*);
void        expr_append_op(op_list_t*,op_t*);

/* creating conditions */
cond_t *        expr_new_cond(e_heap_t*,target_t,op_t*);
cond_list_t *   expr_new_cond_list(e_heap_t*);
void            expr_append_condition(e_heap_t*, cond_list_t *, cond_t*);

/* begin/end entries 
   when an entry is "beginned", is it pushed into a stack and become
   the current entry.
   all added operations and conditions are added to the current entry.

   when an entry is "ended", it is pulled from the stack and become
   a "permanent" entry.
 */
entry_t * expr_new_simple_entry(e_heap_t*,cond_list_t*,op_list_t*);
entry_t * expr_new_compound_entry(e_heap_t* self,cond_list_t*,entry_t*);
entry_t * expr_new_list_entry(e_heap_t* self);
entry_t * expr_new_lookup_entry(e_heap_t* self, target_t selector, int n_sub_entries);
entry_t * expr_new_lookup_entry_case(e_heap_t* self, int value, entry_t * child);
entry_t * expr_new_lookup_entry_case_simple(e_heap_t* self, int value, op_list_t * op_list);

void      expr_add_operation(e_heap_t*,op_t*);
entry_t * expr_add_entry(e_heap_t* self,entry_t * father, entry_t * ent);
int       expr_add_entry_to_lookup(e_heap_t*,entry_t * father, uint64_t lookup_value,entry_t *);


void      expr_compile_table(e_heap_t * self, entry_t * ent, turing_machine_t * tm);


#endif
