#include <stdlib.h>
#include "expression.h"


enum { MAX_NUM_EXPRESSION = 1024,
       MAX_OPERATIONS     = 1024,
       MAX_CONDITIONS     = 1024,
       op_target = tm_op_last_op_type + 1,
       op_lookup = tm_op_last_op_type + 2 };
typedef struct op_s   op_t;
typedef struct cond_s cond_t;
typedef struct expression_s      expression_t;

struct op_s {
    uint8_t  op;
    union {
      // this for binary ops
      struct {
        op_t * left;
        op_t * rite;
      };
      // this is 'leaf' ops, i.e. target values
      target_t tgt;
    };
};  

struct cond_s {
  target_t left;
  target_t rite;
};  


struct entry_heap_s {
  op_t    ops[MAX_OPERATIONS];
  cond_t  conds[MAX_OPERATIONS];
  int     used_ops;
  int     used_conds;
};

e_heap_t * expr_new_heap() {
  e_heap_t * self = calloc(1,sizeof(e_heap_t));
  self->used_ops = 0;
  self->used_conds = 0;
  return self;
}

void expr_destroy_heap(e_heap_t* self) {
  free(self);
}

op_t * expr_new_target(e_heap_t* self,target_t tgt) {
  op_t * op;

  if(self->used_ops >= MAX_OPERATIONS)
    return 0;

  op = &self->ops[self->used_ops++];

  op->op = op_target;
  op->tgt = tgt;

  return op;
}

entry_t * expr_begin_lookup_entry(e_heap_t* self,int n_entries) {
  op_t * op;

  if(self->used_ops >= MAX_OPERATIONS)
    return 0;

  op = &self->ops[self->used_ops++];

  op->op = op_target;
  op->tgt = op_target;

  return op;
}

op_t * expr_new_binary_op(e_heap_t* self,int _op, op_t* left,op_t* rite) {
  op_t * op;

  if(self->used_ops >= MAX_OPERATIONS)
    return 0;

  op = &self->ops[self->used_ops++];
   
  op->op = _op;
  op->left = left;
  op->rite = rite;

  return op;
}

cond_t * expr_new_cond(e_heap_t* self,target_t left,target_t rite) {
  cond_t * cond;

  if(self->used_conds >= MAX_CONDITIONS)
    return 0;

  cond = &self->conds[self->used_conds++];
  cond->left = left;
  cond->rite = rite;

  return cond;
}

