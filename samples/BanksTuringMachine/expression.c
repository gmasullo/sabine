#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include "expression.h"
#include "utlist.h"
#include "pool_allocator.h"


enum { MAX_NUM_EXPRESSION = 1024,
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


static void _print_op(op_t * op) {
  if(op->op == op_target) {
    tgt_print(op->tgt);
  } else {
    printf("<N/A>");
  }
}


enum {
  ek_simple,
  ek_compound,
  ek_lookup
};

typedef struct entry_simple_s {
  cond_t * cond_head;
  op_t   * op_head;
  int      n_ops;
  int      n_conds;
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
  op_t *   rite;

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

  op_t *   op_head;
  int      ops_count;


  entry_t * entry_head;
  entry_t * entries_count;
};

static void _append_condition(e_heap_t * self, cond_t * cond) {
  DL_APPEND(self->cond_head,cond);
  self->conds_count ++;
}

static void _append_operation(e_heap_t * self, op_t * op) {
  DL_APPEND(self->op_head,op);
  self->ops_count ++;
}

void expr_add_entry(e_heap_t* self,entry_t * ent) {
  DL_APPEND(self->entry_head,ent);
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
  self->op_head = 0;
  self->ops_count = 0;
  self->entries_count = 0;
  self->entry_head = 0;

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

cond_t * expr_new_cond(e_heap_t* self,target_t left,op_t * rite) {
  cond_t * cond;

  cond = PA_ALLOC(self->cond_pool);
  if(cond == 0)
    return 0;
  cond->left = left;
  cond->rite = rite;

  return cond;
}

void expr_add_condition(e_heap_t * self,cond_t* cond) {
  _append_condition(self, cond);
}

void expr_add_operation(e_heap_t* self,op_t* op) {
  _append_operation(self, op);
  //printf("   Adding operation '%s', left: ", tm_get_oper_label(op->op));
  //_print_op(op->left); printf(" - rite: "); _print_op(op->rite); printf("\n");
}

entry_t * expr_new_simple_entry(e_heap_t* self) {
  /* when a simple entry is started, a list of condition must be already present.
     this must be guaranteed by the user of the heap.
     currently the grammar guarantees this */
  assert(self->conds_count > 0);

  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_simple;
  entry->simple.cond_head = self->cond_head;
  entry->simple.op_head = self->op_head;
  entry->simple.n_conds = self->conds_count;
  entry->simple.n_ops = self->ops_count;

  self->cond_head = 0;
  self->conds_count = 0;
  self->op_head = 0;
  self->ops_count = 0;

  return entry;
}

entry_t * expr_begin_compound_entry(e_heap_t* self) {
  return 0;
}
entry_t * expr_begin_lookup_entry(e_heap_t* self,int n_entries) {
  return 0;
}

static int _compile_expression(op_t * op, turing_machine_t * tm, int entry_idx) {
  target_t left, rite;
  if(op->op == op_target) {
    return op->tgt;
  } else {
    const char * label = tm_get_oper_label(op->op);
    switch(op->op) {
      case tm_op_assign:
        assert(op->rite->op == op_target);
        assert(op->left->op == op_target);
        left = _compile_expression(op->left,tm,entry_idx);
        rite = _compile_expression(op->rite,tm,entry_idx);
        tm_add_operation_to_entry(tm, entry_idx, op->op, left, rite, TGT_INVALID);
        break;
      case tm_op_move_left:
      case tm_op_move_rite:
        assert(op->rite == 0);
        assert(op->left == 0);
        tm_add_operation_to_entry(tm, entry_idx, op->op, TGT_INVALID, TGT_INVALID, TGT_INVALID);
        break;
      default:
        printf("COMPILING EXPRESSION: '%s'\n",label);
        break;

    }
  }
  return 0;
}

void expr_compile_table(e_heap_t * self, turing_machine_t * tm) {
  entry_t * ent;
  cond_t  * cond;
  op_t * op;
  printf("Compiling table\n");
  DL_FOREACH(self->entry_head,ent) {
    assert(ent->kind == ek_simple);
    int ent_idx = tm_start_simple_entry(tm, ent->simple.n_conds);
    int cond_idx = 0;
    printf("*** ENTRY %d\n",ent_idx);
    DL_FOREACH(ent->simple.cond_head,cond) {
      assert( cond->rite->op == op_target );
      tm_add_condition_to_entry(tm, ent_idx, cond_idx, cond->left, cond->rite->tgt);
      cond_idx ++;
    }
    DL_FOREACH(ent->simple.op_head,op) {
      printf("Compiling operation '%s'\n", tm_get_oper_label(op->op));
      _compile_expression(op,tm,ent_idx);
    }
  }
}
