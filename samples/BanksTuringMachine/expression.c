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
typedef struct cond_list_s       cond_list_t;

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

struct cond_list_s {
  cond_t * head;
  int      count;
};

struct op_list_s {
  op_t * head;
  int      count;
};

#if 0
static void _print_op(op_t * op) {
  if(op->op == op_target) {
    tgt_print(op->tgt);
  } else {
    printf("<N/A>");
  }
}
#endif


enum {
  ek_simple,
  ek_compound,
  ek_list,
  ek_lookup,
  ek_lookup_case
};

typedef struct entry_list_s {
  entry_t * father;
  entry_t * children;
} entry_list_t;

typedef struct entry_simple_s {
  cond_list_t * cond_list;
  op_list_t * op_list;
} entry_simple_t;

typedef struct entry_compound_s {
  entry_t *     father;
  cond_list_t * cond_list;
  entry_t *     children;;
} entry_compund_t;

typedef struct entry_lookup_s {
  target_t  selector;
  int       n_entries;
  entry_t * father;
  entry_t **entry_array;
} entry_lookup_t;

typedef struct entry_lookup_entry_s {
  int       value;
  entry_t  * child;
} entry_lookup_case_t;

struct entry_s {
  short kind;

  union {
    entry_simple_t      simple;
    entry_compund_t     compound;
    entry_lookup_t      lookup;
    entry_lookup_case_t lookup_case;
    entry_list_t        list;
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
  PA_TYPE(entry_t) entry_pool;
  PA_TYPE(cond_list_t) cond_list_pool;
  PA_TYPE(op_list_t) op_list_pool;
  /* ~*~ ~*~ ~*~ ~*~ ~*~ ~*~ ~*~ */

  op_t *   op_head;
  int      ops_count;

};


static void _append_operation(e_heap_t * self, op_t * op) {
  DL_APPEND(self->op_head,op);
  self->ops_count ++;
}

#if 0
static void _compound_entry_add_child(entry_t * self, entry_t * child) {
  assert(self->kind == ek_compound);
  DL_APPEND(self->compound.entry_head,child);
  self->compound.entry_count ++;
}
#endif

static void _list_entry_add_child(entry_t * self, entry_t * child) {
  assert(self->kind == ek_list);
  DL_APPEND(self->list.children,child);
}

entry_t * expr_add_entry(e_heap_t* self,entry_t * father, entry_t * ent) {
  assert(father->kind == ek_compound || father->kind == ek_list);
//  if(father->kind == ek_compound) 
//    _compound_entry_add_child(father,ent);
//  else 
  if(father->kind == ek_list) {
    printf("APPENDING TO LIST OF ENTRIES (kind: %d)\n",ent->kind);
    _list_entry_add_child(father,ent);
  } else
    assert(0 && "internal error");
  return father;
}



static entry_t * _allocate_entry(e_heap_t * self) {
  entry_t * entry = PA_ALLOC(self->entry_pool);
  return entry;
}

entry_t * expr_new_compound_entry(e_heap_t* self, cond_list_t * cond_list, entry_t * children) {
  assert(children->kind == ek_list);
  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_compound;
  entry->compound.cond_list = cond_list;
  entry->compound.children = children;

  return entry;
}

e_heap_t * expr_new_heap() {
  e_heap_t * self = calloc(1,sizeof(e_heap_t));


  PA_INIT(self->op_pool);
  PA_INIT(self->cond_pool);
  PA_INIT(self->entry_pool);


  self->op_head = 0;
  self->ops_count = 0;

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

void expr_add_operation(e_heap_t* self,op_t* op) {
  _append_operation(self, op);
}

entry_t * expr_new_list_entry(e_heap_t* self) {
  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_list;
  entry->list.father = 0;
  entry->list.children = 0;

  return entry;
}

int expr_add_entry_to_lookup(e_heap_t* self,entry_t * father,uint64_t lookup_value,entry_t * ent)  {
  assert(father->kind == ek_lookup);

  if(lookup_value < father->lookup.n_entries) {
    father->lookup.entry_array[lookup_value] = ent;
    return 0;
  }
  return -1;
}


entry_t * expr_new_lookup_entry(e_heap_t* self, target_t selector, int n_sub_entries) {
  assert(self->ops_count == 0);

  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_lookup;
  entry->lookup.selector = selector;
  entry->lookup.n_entries = n_sub_entries;
  entry->lookup.entry_array = calloc(n_sub_entries,sizeof(entry_t*));

  return entry;
}

entry_t * expr_new_lookup_entry_case(e_heap_t* self, int value, entry_t * child) {
  assert(self->ops_count == 0);

  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_lookup_case;
  entry->lookup_case.child = child;

  return entry;
}

entry_t * expr_new_simple_entry(e_heap_t* self, cond_list_t * cond_list, op_list_t * op_list) {
  /* when a simple entry is started, a list of condition must be already present.
     this must be guaranteed by the user of the heap.
     currently the grammar guarantees this */
  //assert(self->conds_count > 0);

  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_simple;
  entry->simple.cond_list = cond_list;
  entry->simple.op_list = op_list;

  return entry;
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
        assert(0);
        break;

    }
  }
  return 0;
}



#if 0
entry_t * expr_end_entry(e_heap_t* self) {
  assert((self->current_entry->kind == ek_compound || 
          self->current_entry->kind == ek_lookup) && 
         self->current_entry->compound.father);
  entry_t * entry = self->current_entry;
  printf("ENDING ENTRY %d\n",entry->kind);
  switch(entry->kind) {
    case ek_compound:
      self->current_entry = entry->compound.father;
      break;
    case ek_lookup:
      self->current_entry = entry->lookup.father;
      break;
    default:
      assert(0);
      break;
  }
  printf("CHANGED WITH ENTRY %d\n",self->current_entry->kind);
  return entry;
}
#endif

static void _populate_conditions(turing_machine_t * tm, int ent_idx, cond_t * head) {
  cond_t * cond;
  int cond_idx;

  cond_idx = 0;
  DL_FOREACH(head,cond) {
    assert( cond->rite->op == op_target );
    tm_add_condition_to_entry(tm, ent_idx, cond_idx, cond->left, cond->rite->tgt);
    cond_idx ++;
  }
}

static int _compile_entry(e_heap_t * self, entry_t * ent, turing_machine_t * tm, int depth) {
  op_t * op;
  switch(ent->kind) {
    case ek_simple:
      {
        int ent_idx = tm_start_simple_entry(tm, ent->simple.cond_list->count,depth);
        //printf("*** ENTRY %d\n",ent_idx);
        printf("Compiling simple entry\n");
        _populate_conditions(tm, ent_idx, ent->simple.cond_list->head);
        DL_FOREACH(ent->simple.op_list->head,op) {
          //printf("Compiling operation '%s'\n", tm_get_oper_label(op->op));
          _compile_expression(op,tm,ent_idx);
        }
        return 1;
      }
    case ek_compound:
      {
        int sub_entries_n = 0;
        printf("Compiling compound entry\n");
        entry_t * sub_entry;
        int ent_idx = tm_start_compound_entry(tm, ent->compound.cond_list->count,depth);
        _populate_conditions(tm, ent_idx, ent->compound.cond_list->head);
        sub_entries_n = _compile_entry(self, ent->compound.children, tm, depth);
#if 0
        DL_FOREACH(ent->compound.children, sub_entry) {
          sub_entries_n += _compile_entry(self, sub_entry, tm, depth);
        }
#endif
        tm_set_total_sub_entries_for_compound(tm, ent_idx, sub_entries_n);
      }
      break;
    case ek_lookup:
      {
        printf("Compiling a lookup entry (with %d cases)\n",
            ent->lookup.n_entries);
        int i;
        for(i=0; i<ent->lookup.n_entries; i++) {
          entry_t * subentry;
          subentry = ent->lookup.entry_array[i];
          if(subentry) {
            printf(" - entry for %d is not default\n",i);
            _compile_entry(self,subentry,tm,depth);
          } else {
            printf(" - entry for %d is default\n",i);
          }
        }
          
      }
      break;
    case ek_list:
      {
        printf("Compiling list entry\n");
        int sub_entries_n = 0;
        entry_t * sub_entry;
        DL_FOREACH(ent->list.children, sub_entry) {
          sub_entries_n += _compile_entry(self, sub_entry, tm, depth);
        }
      }
      break;
    default:
      printf("INTERNAL ERROR: unable to compile entry of type %d\n",ent->kind);
      assert(0);
  }
  return 0;
}

void expr_compile_table(e_heap_t * self, entry_t * ent, turing_machine_t * tm) {
  int total_entries = 0;
  printf("Compiling table from entry %p\n",ent);
  _compile_entry(self,ent,tm,0);
  printf("Entries compiled: %d\n",total_entries);
}

cond_list_t * expr_new_cond_list(e_heap_t*self) {
  cond_list_t * cond_list = PA_ALLOC(self->cond_list_pool);
  cond_list->count = 0;
  cond_list->head = 0;
  return cond_list;
}

void expr_append_condition(e_heap_t* self, cond_list_t * cond_list, cond_t* cond) {
  DL_APPEND(cond_list->head,cond);
  cond_list->count++;
}

op_list_t * expr_new_op_list(e_heap_t* self) {
  op_list_t * op_list = PA_ALLOC(self->op_list_pool);
  op_list->head = 0;
  op_list->count = 0;
  return op_list;
}

void expr_append_op(op_list_t* op_list,op_t* op) {
  DL_APPEND(op_list->head,op);
  op_list->count ++;
}
