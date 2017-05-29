#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include "expression.h"
#include "utlist.h"
#define PA_MAX_OBJECTS 2048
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
    int    line;
    int    col;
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

#if 1
static void _print_op(op_t * op, int root) {
  if(!op)
    return;
  if(op->op == op_target) 
    tgt_print(op->tgt);
  else {
    const char * op_str;
    root = 0;
    switch(op->op) {
      case tm_op_assign: op_str = "<-"; break;
      case tm_op_plus: op_str = "+"; break;
      default: op_str = "???"; break;
    }
    if(!root) 
      printf("("); 
     _print_op(op->left,root); 
     printf(" %s ",op_str); 
     _print_op(op->rite,root); 
    if(!root) 
      printf(")"); 
  }
}
#endif


enum {
  ek_simple,   // 0
  ek_compound, // 1
  ek_list,     // 2
  ek_lookup,   // 3
  ek_lookup_case, // 4
  ek_lookup_case_simple, // 5
};

typedef struct entry_list_s {
  entry_t * children;
} entry_list_t;

typedef struct entry_simple_s {
  cond_list_t * cond_list;
  op_list_t * op_list;
} entry_simple_t;

typedef struct entry_compound_s {
  cond_list_t * cond_list;
  entry_t *     children;;
} entry_compund_t;

typedef struct entry_lookup_s {
  target_t  selector;
  int       n_entries;
  entry_t * children;
  entry_t **entry_array;
} entry_lookup_t;

typedef struct entry_lookup_entry_s {
  int       value;
  entry_t  * child;
  int       goto_idx;
} entry_lookup_case_t;

typedef struct entry_lookup_entry_simple {
  int          value;
  op_list_t  * op_list;
  int       goto_idx;
} entry_lookup_case_simple_t;

struct entry_s {
  short kind;

  union {
    entry_simple_t      simple;
    entry_compund_t     compound;
    entry_lookup_t      lookup;
    entry_lookup_case_t lookup_case;
    entry_lookup_case_simple_t lookup_case_simple;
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
};


static void _list_entry_add_child(entry_t * self, entry_t * child) {
  assert(self->kind == ek_list);
  DL_APPEND(self->list.children,child);
}

entry_t * expr_add_entry(e_heap_t* self,entry_t * father, entry_t * ent) {
  assert(father->kind == ek_list);
  _list_entry_add_child(father,ent);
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
  PA_INIT(self->cond_list_pool);
  PA_INIT(self->op_list_pool);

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

op_t * expr_new_binary_op(e_heap_t* self,int _op, op_t* left,op_t* rite, int line,int col) {
  op_t * op;

  op = PA_ALLOC(self->op_pool);

  if(op == 0)
    return 0;
   
  op->op = _op;
  op->left = left;
  op->rite = rite;
  op->line = line;
  op->col = col;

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

entry_t * expr_new_list_entry(e_heap_t* self) {
  entry_t * entry = _allocate_entry(self);
  entry->kind = ek_list;
  entry->list.children = 0;
  return entry;
}

#if 0
int expr_add_entry_to_lookup(e_heap_t* self,entry_t * father,uint64_t lookup_value,entry_t * ent)  {
  assert(father->kind == ek_lookup);

  if(lookup_value < father->lookup.n_entries) {
    father->lookup.entry_array[lookup_value] = ent;
    return 0;
  }
  return -1;
}
#endif


entry_t * expr_new_lookup_entry(e_heap_t* self, target_t selector, int n_sub_entries,entry_t * children) {
  entry_t * entry = _allocate_entry(self);

  entry->kind = ek_lookup;
  entry->lookup.selector = selector;
  entry->lookup.n_entries = n_sub_entries;
  entry->lookup.entry_array = calloc(n_sub_entries,sizeof(entry_t*));
  entry->lookup.children = children;

  return entry;
}

entry_t * expr_new_lookup_entry_case(e_heap_t* self, int value, entry_t * child) {
  entry_t * entry = _allocate_entry(self);
  entry->kind = ek_lookup_case;
  entry->lookup_case.child = child;
  entry->lookup_case.value = value;
  return entry;
}

entry_t * expr_new_lookup_entry_case_simple(e_heap_t* self, int value, op_list_t * op_list) {
  entry_t * entry = _allocate_entry(self);
  entry->kind = ek_lookup_case_simple;
  entry->lookup_case_simple.op_list = op_list;
  entry->lookup_case_simple.value = value;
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


// ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
enum { MAX_REGS = 20 };
typedef struct register_allocator_s {
  int regs[MAX_REGS];
  int ptr;
} regalloc_t;

static void _regalloc_init(regalloc_t * regalloc) {
  int i;
  for(i=0; i<MAX_REGS; i++) 
    regalloc->regs[i] = MAX_REGS - i - 1;
  regalloc->ptr = MAX_REGS-1;
}
static target_t _regalloc_pop_reg(regalloc_t * regalloc, int size) {
  assert(regalloc->ptr>0);
  target_t res;
  TGT_INIT(res,TGT_VALUE_KIND_REG,regalloc->regs[regalloc->ptr--],0,size-1);
  return res;
}
static void _regalloc_push_reg(regalloc_t * regalloc, target_t reg) {
  assert(regalloc->ptr<MAX_REGS-1);
  if(TGT_IS_REG(reg)) 
    regalloc->regs[++regalloc->ptr] = TGT_READ_INDX(reg);
}

// ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


#define compexpr_error(_op,str,...) do {\
  fprintf(stderr,"ERROR:%d:%d - ",_op->line,_op->col);\
  fprintf(stderr,str,## __VA_ARGS__);\
  fprintf(stderr,"\n");\
  exit(1);\
} while(0)

static target_t _compile_expression(op_t * op, turing_machine_t * tm, int entry_idx, regalloc_t * regalloc) {
  target_t left, rite, res;
  int sleft,srite;
  if(op->op == op_target) {
    return op->tgt;
  } else {
    const char * label = tm_get_oper_label(op->op);
    switch(op->op) {
      case tm_op_assign:
        assert(op);
        //_print_op(op,1); printf("\n");

        // should check that left is an "lvalue"...
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        rite = _compile_expression(op->rite,tm,entry_idx,regalloc);
        tm_add_operation_to_entry(tm, entry_idx, op->op, left, rite, TGT_INVALID);
        break;
      // binary expressions that need same size of left and rite (and result)
      case tm_op_and:
      case tm_op_or:
      case tm_op_xor:
      case tm_op_plus:
      case tm_op_minus:
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        rite = _compile_expression(op->rite,tm,entry_idx,regalloc);
        sleft = TGT_GET_TGT(left);
        srite = TGT_GET_TGT(rite);
        /* adjust size if one of the operands is a constant */
        if(TGT_IS_CON(rite)) {
          TGT_WRITE_FROM(rite,0);
          TGT_WRITE_TO(rite,sleft-1);
          srite = TGT_GET_TGT(rite);
        } else if(TGT_IS_CON(left)) {
          TGT_WRITE_FROM(left,0);
          TGT_WRITE_TO(left,srite-1);
          sleft = TGT_GET_TGT(left);
        }
        if(sleft != srite) 
          compexpr_error(op,"Operand size mismatch left:%d, rite:%d, op: %s",sleft,srite,label);
        res = _regalloc_pop_reg(regalloc,sleft);
        tm_add_operation_to_entry(tm, entry_idx, op->op, res,left, rite);
        _regalloc_push_reg(regalloc,left);
        _regalloc_push_reg(regalloc,rite);
        return res;
      case tm_op_move_left:
      case tm_op_move_rite:
        assert(op->rite == 0);
        assert(op->left == 0);
        tm_add_operation_to_entry(tm, entry_idx, op->op, TGT_INVALID, TGT_INVALID, TGT_INVALID);
        break;

      case tm_op_callback_execute:
        tm_add_operation_to_entry(tm, entry_idx, op->op, left, TGT_INVALID, TGT_INVALID);
        break;

      case tm_op_logical_or:
      case tm_op_logical_and:
        // don't need to check size here
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        rite = _compile_expression(op->rite,tm,entry_idx,regalloc);
        res = _regalloc_pop_reg(regalloc,1);
        tm_add_operation_to_entry(tm, entry_idx, op->op, res,left, rite);
        _regalloc_push_reg(regalloc,left);
        _regalloc_push_reg(regalloc,rite);
        break;

      case tm_op_lt:
      case tm_op_lte:
      case tm_op_gt:
      case tm_op_gte:
      case tm_op_eq:
      case tm_op_not_eq:
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        rite = _compile_expression(op->rite,tm,entry_idx,regalloc);
        sleft = TGT_GET_TGT(left);
        srite = TGT_GET_TGT(rite);
        /* adjust size if one of the operands is a constant */
        if(TGT_IS_CON(rite)) {
          TGT_WRITE_FROM(rite,0);
          TGT_WRITE_TO(rite,sleft-1);
          srite = TGT_GET_TGT(rite);
        } else if(TGT_IS_CON(left)) {
          TGT_WRITE_FROM(left,0);
          TGT_WRITE_TO(left,srite-1);
          sleft = TGT_GET_TGT(left);
        }
        if(sleft != srite) 
          compexpr_error(op,"Operand size mismatch left:%d, rite:%d, op: %s",sleft,srite,label);
        res = _regalloc_pop_reg(regalloc,1);
        tm_add_operation_to_entry(tm, entry_idx, op->op, res,left, rite);
        _regalloc_push_reg(regalloc,left);
        _regalloc_push_reg(regalloc,rite);
        return res;

      case tm_op_read_at:
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        res = _regalloc_pop_reg(regalloc, tm_get_input_size(tm));
        tm_add_operation_to_entry(tm, entry_idx, op->op, res,left, TGT_INVALID);
        _regalloc_push_reg(regalloc,left);
        return res;

      case tm_op_write_at:
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        rite = _compile_expression(op->rite,tm,entry_idx,regalloc);
        res = _regalloc_pop_reg(regalloc,1);
        tm_add_operation_to_entry(tm, entry_idx, op->op, res,left, rite);
        _regalloc_push_reg(regalloc,left);
        _regalloc_push_reg(regalloc,rite);
        return res;

      case tm_op_extend_signed:
      case tm_op_extend:
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        rite = _compile_expression(op->rite,tm,entry_idx,regalloc);
        if(!TGT_IS_CON(rite)) {
          compexpr_error(op,"Extending require a constant number as rite operand");
        }
        int size = tm_get_constant_from_target(tm, rite);
        res = _regalloc_pop_reg(regalloc,size);
        tm_add_operation_to_entry(tm, entry_idx, op->op, res,left, rite);
        _regalloc_push_reg(regalloc,left);
        _regalloc_push_reg(regalloc,rite);
        return res;


      // not yet implemented
      case tm_op_arith_sl:
      case tm_op_arith_sr:
        left = _compile_expression(op->left,tm,entry_idx,regalloc);
        rite = _compile_expression(op->rite,tm,entry_idx,regalloc);
        if(!TGT_IS_CON(rite)) 
          compexpr_error(op,"Right/Left shift rite operand is not constant");
        res = _regalloc_pop_reg(regalloc, tm_get_constant_from_target(tm, left));
        tm_add_operation_to_entry(tm, entry_idx, op->op, res,left, rite);
        _regalloc_push_reg(regalloc,left);
        _regalloc_push_reg(regalloc,rite);
        return res;

      case tm_op_compose:
      case tm_op_not:


      default:
        printf("COMPILING EXPRESSION: '%s'\n",label);
        assert(0);
        break;

    }
  }
  return 0;
}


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

static int _dump_entry(e_heap_t * self, entry_t * ent, int depth) {
  entry_t * sub_ent;
  if(depth > 20)  {
    exit(1);
  }
  int spaces = (depth + 1) * 2;
  switch(ent->kind) {
    case ek_simple:
      {
        printf("%*c simple entry at %p\n",spaces,' ',ent);
      }
      break;
    case ek_compound:
      {
        entry_t * head;
        printf("%*c compound entry at %p\n",spaces,' ',ent);
        DL_FOREACH(ent->compound.children,sub_ent) {
          _dump_entry(self,sub_ent,depth+1);
        }
      }
      break;
    case ek_lookup:
      {
        printf("%*c lookup wth %d entry at %p [CHILD=%p]\n",spaces,' ',ent->lookup.n_entries,ent,ent->lookup.children);
        assert(ent->lookup.children->kind == ek_list);
        entry_t * head = ent->lookup.children->list.children;
        DL_FOREACH(head,sub_ent) {
          _dump_entry(self,sub_ent,depth+1);
        }
      }
      break;
    case ek_list:
      {
        printf("%*c list entry at %p\n",spaces,' ',ent);
        DL_FOREACH(ent->list.children,sub_ent) {
          _dump_entry(self,sub_ent,depth+1);
        }
      }
      break;
    case ek_lookup_case:
        printf("%*c lookup case entry at %p [VALUE: %d] child:%p\n",spaces,' ',ent,ent->lookup_case.value,
            ent->lookup_case.child);
        assert(ent->lookup_case.child->kind == ek_list);
        entry_t * head = ent->lookup_case.child->list.children;
        DL_FOREACH(ent->lookup_case.child->list.children,sub_ent) {
          _dump_entry(self,sub_ent,depth+1);
        }
        break;
    case ek_lookup_case_simple:
        printf("%*c lookup case simple entry at %p [VALUE: %d]\n",spaces,' ',ent,ent->lookup_case_simple.value);
        break;
    default:
      printf("INTERNAL ERROR: unable to compile entry of type %d\n",ent->kind);
      assert(0);
  }
  return 0;
}

static int _compile_entry(e_heap_t * self, entry_t * ent, turing_machine_t * tm, int depth) {
  op_t * op;
  depth = 0;
  regalloc_t regalloc;
  switch(ent->kind) {
    case ek_simple:
      {
        int ent_idx = tm_start_simple_entry(tm, ent->simple.cond_list->count,depth);
        _regalloc_init(&regalloc);
        _populate_conditions(tm, ent_idx, ent->simple.cond_list->head);
        DL_FOREACH(ent->simple.op_list->head,op) {
          _compile_expression(op,tm,ent_idx,&regalloc);
        }
        return 1;
      }
    case ek_lookup_case_simple:
      {
        int ent_idx = tm_start_simple_entry(tm, 0,depth);
        _regalloc_init(&regalloc);
        DL_FOREACH(ent->simple.op_list->head,op) {
          _compile_expression(op,tm,ent_idx,&regalloc);
        }
        return 1;
      }
    case ek_compound:
      {
        int sub_entries_n = 0;
        entry_t * sub_entry;
        int ent_idx = tm_start_compound_entry(tm, ent->compound.cond_list->count,depth);
        _populate_conditions(tm, ent_idx, ent->compound.cond_list->head);
        sub_entries_n = _compile_entry(self, ent->compound.children, tm, depth+1);
        tm_set_total_sub_entries_for_compound(tm, ent_idx, sub_entries_n);
        return sub_entries_n;
      }
      break;
    case ek_lookup_case:
        return _compile_entry(self,ent->lookup_case.child,tm,depth);
    case ek_lookup:
      {
        entry_t * subentry;
        int i;
        int sub_entries_n = 1;

        assert(ent->lookup.children->kind == ek_list);
        DL_FOREACH(ent->lookup.children->list.children,subentry) {
          switch(subentry->kind) {
            case ek_lookup_case_simple:
              assert(subentry->lookup_case_simple.value < ent->lookup.n_entries); // TODO: this should not be an assert
              ent->lookup.entry_array[subentry->lookup_case_simple.value] = subentry;
              break;
            case ek_lookup_case:
              assert(subentry->lookup_case.value < ent->lookup.n_entries); // TODO: this should not be an assert
              ent->lookup.entry_array[subentry->lookup_case.value] = subentry;
              break;
            default:
              printf("Internal inconsistency, for sub entry of kind %d\n",subentry->kind);
              assert(0 && "Internal inconsistency");
          }
        }

        int ent_idx = tm_start_lookup_entry(tm,
            ent->lookup.selector, 
            ent->lookup.n_entries, 
            depth);

        for(i=0; i<ent->lookup.n_entries; i++) {
          subentry = ent->lookup.entry_array[i];
          if(subentry) {
            int ptr_idx = tm_get_n_entries(tm);
            sub_entries_n += _compile_entry(self,subentry,tm,depth+1);
            tm_add_entry_to_lookup(tm, ent_idx, i, ptr_idx);
            int goto_idx = tm_start_goto_entry(tm, depth);
            if(subentry->kind == ek_lookup_case_simple) {
              subentry->lookup_case_simple.goto_idx = goto_idx;
            } else if(subentry->kind == ek_lookup_case) {
              subentry->lookup_case.goto_idx = goto_idx;
            } else {
              assert(0 && "Internal error");
            }
          } else {
            //printf(" - entry for %d is default\n",i);
            // THIS IS DEFAULT.....
          }
        }
        tm_add_next_to_lookup(tm, ent_idx, tm_get_n_entries(tm));
        DL_FOREACH(ent->lookup.children->list.children,subentry) {
          int goto_idx;
          if(subentry->kind == ek_lookup_case_simple) {
            goto_idx = subentry->lookup_case_simple.goto_idx;
          } else if(subentry->kind == ek_lookup_case) {
            goto_idx = subentry->lookup_case.goto_idx;
          } else {
            assert(0 && "Internal error");
          }
          tm_set_goto_target_(tm, goto_idx, tm_get_n_entries(tm));
        }
        return sub_entries_n;  
      }
      break;
    case ek_list:
      {
        int sub_entries_n = 0;
        entry_t * sub_entry;
        DL_FOREACH(ent->list.children, sub_entry) {
          sub_entries_n += _compile_entry(self, sub_entry, tm, depth);
        }
        return sub_entries_n;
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
  total_entries = _compile_entry(self,ent,tm,0);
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
  assert(op);
  DL_APPEND(op_list->head,op);
  op_list->count ++;
}
