#include <stdlib.h>
#include <assert.h>
#include "expression.h"
#include "utlist.h"
#include "pool_allocator.h"


enum { MAX_NUM_EXPRESSION = 1024,
       MAX_OPERATIONS     = 1024,
       MAX_CONDITIONS     = 1024,
       MAX_ENTRIES        = 1024,
       op_target = tm_op_last_op_type + 1 };


typedef struct op_s              op_t;
typedef struct cond_s            cond_t;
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
    op_t * next;
    op_t * prev;
};  


enum {
  ek_simple,
  ek_compound,
  ek_lookup
};

typedef struct entry_simple_s {
  cond_t * cond_head;
  op_t   * op_head;
} entry_simple_t;

typedef struct entry_compound_s {
  cond_t *  cond_head;
  entry_t * entry_head;
} entry_compund_t;

typedef struct entry_lookup_s {
  target_t  selector;
  int       n_entries;
  entry_t * entry_array;
} entry_lookup_t;

struct entry_s {
  short kind;

  union {
    entry_simple_t   simple;
    entry_compund_t  compound;
    entry_lookup_t   lookup;
  };

  entry_t * next;
  entry_t * prev;
};

struct cond_s {
  target_t left;
  target_t rite;

  cond_t * next;
  cond_t * prev;
};  


struct entry_heap_s {
  /* dynamic allocation stuff   */
  PA_TYPE(op_t)    op_pool;
  PA_TYPE(cond_t)  cond_pool;
  PA_TYPE(entry_t) entry_pool;;
  /* ~*~ ~*~ ~*~ ~*~ ~*~ ~*~ ~*~ */

  cond_t * cond_head;
  int      conds_count;
};

static void _append_condition(e_heap_t * self, cond_t * cond) {
  DL_APPEND(self->cond_head,cond);
  self->conds_count ++;
}

static entry_t * _allocate_entry(e_heap_t * self) {
  entry_t * entry = PA_ALLOC(self->entry_pool);
  return entry;
}

e_heap_t * expr_new_heap() {
  e_heap_t * self = calloc(1,sizeof(e_heap_t));


  PA_INIT(self->op_pool);
  PA_INIT(self->cond_pool);
  PA_INIT(self->entry_pool);


  self->cond_head = 0;
  self->conds_count = 0;
  return self;
}

void expr_destroy_heap(e_heap_t* self) {
  free(self);
}

op_t * expr_new_target(e_heap_t* self,target_t tgt) {
  op_t * op;

  op = PA_ALLOC(self->op_pool);
  if(op == 0)
    return 0;

  op->op = op_target;
  op->tgt = tgt;

  return op;
}

op_t * expr_new_binary_op(e_heap_t* self,int _op, op_t* left,op_t* rite) {
  op_t * op;


  op = PA_ALLOC(self->op_pool);

  if(op == 0)
    return 0;
   
  op->op = _op;
  op->left = left;
  op->rite = rite;

  return op;
}

cond_t * expr_new_cond(e_heap_t* self,target_t left,target_t rite) {
  cond_t * cond;


  cond = PA_ALLOC(self->cond_pool);
  if(cond == 0)
    return 0;
  cond->left = left;
  cond->rite = rite;

  _append_condition(self,cond);
  return cond;
}

entry_t * expr_begin_simple_entry(e_heap_t* self) {
  /* when a simple entry is started, a list of condition must be already present.
     this must be guaranteed by the user of the heap.
     currently the grammar guarantees this */
  assert(self->conds_count > 0);

  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_simple;
  entry->simple.cond_head = self->cond_head;

  self->cond_head = 0;
  self->conds_count = 0;

  return entry;

}

entry_t * expr_begin_compound_entry(e_heap_t* self) {
}
entry_t * expr_begin_lookup_entry(e_heap_t*,int n_entries);
