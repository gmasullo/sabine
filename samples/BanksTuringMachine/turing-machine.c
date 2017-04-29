#include <string.h>
#include <stdio.h>
#include <limits.h>
#include <assert.h>
#include <lauxlib.h>
#include <signal.h>
#include "parser.h"
#include "turing-machine.h"
#include "expr.h"

#include "c64ram.h"


static char * current_error = 0;

static int  __tm_pop_register(turing_machine_t * self);
static void __tm_push_register(turing_machine_t * self, int reg);

#ifdef TRACE_PUSH_POP
#define tm_pop_register(_slf) \
  (printf("POP AT LINE %d\n",__LINE__), __tm_pop_register(_slf))

#else
#define tm_pop_register(_slf) \
  __tm_pop_register(_slf)
#endif

#ifdef TRACE_PUSH_POP
#define tm_push_register(_slf,_reg) \
  (printf("PUSH AT LINE %d\n",__LINE__), __tm_push_register(_slf,_reg))
#else
#define tm_push_register(_slf,_reg) \
   __tm_push_register(_slf,_reg)
#endif

#ifdef NDEBUG
#define g_assert(cond) 
#else
#define g_assert(cond) do {\
    if(!(cond)) {\
      printf("******************************\n");\
      printf("While running  entry '%d'\n", self->executed_entry);\
      printf("Assert failed: '%s'\n", #cond);\
      printf("******************************\n");\
      abort();\
    }\
  } while(0)
#endif

#define _CHECK_IF_STATE_TARGET_IS_VALID(_tm,_tgt) (\
    (TGT_READ_KIND(_tgt) == TGT_VALUE_KIND_STA) &&\
    (TGT_READ_FROM(_tgt) <= TGT_READ_TO(_tgt)) &&\
    (TGT_READ_TO(_tgt) - TGT_READ_FROM(_tgt) <= 64) &&\
    (TGT_READ_TO(_tgt) - TGT_READ_FROM(_tgt) <= (_tm)->sta_bit_size))

#define _CHECK_IF_INP_TARGET_IS_VALID(_tm,_tgt) (\
    (TGT_READ_KIND(_tgt) == TGT_VALUE_KIND_INP) &&\
    (TGT_READ_FROM(_tgt) <= TGT_READ_TO(_tgt)) &&\
    (TGT_READ_TO(_tgt) - TGT_READ_FROM(_tgt) <= 64) &&\
    (TGT_READ_TO(_tgt) - TGT_READ_FROM(_tgt) <= (_tm)->inp_bit_size))

#define _GET_TGT_SIZE(_tgt) \
  (TGT_READ_TO(_tgt) - TGT_READ_FROM(_tgt) + 1)

#define _NBIT_MASK(_nbits) \
        ((1 << (_nbits)) - 1)

#define TGT_IS_SPECIAL_REG(_tgt)  ((TGT_READ_INDX(_tgt) >= REG_FIRST_SPECIAL_REG) && (TGT_READ_INDX(_tgt) <= REG_LAST_SPECIAL_REG))

static int tm_add_operation(turing_machine_t * self, uint8_t op, target_t res, target_t left, target_t rite);
static void _prepare_entry(turing_machine_t * self, int idx);




struct callbacks {
  callback_t * pre_step;
  callback_t * post_step;
  callback_t * on_cond_match;
  /* not maskable */
  callback_t * on_state_not_defined;;
  callback_t * on_interrupt;;
};

static void indent(int level) {
  if(level) {
    level*=5;
    printf("%*c",level,' ');
  }
}

static void _exec_callback_not_maskable(turing_machine_t * self, callback_t * callback) {
  if(callback) {
    int err=luaL_dostring(self->lua,callback->code);
    if (err) {
      fprintf(stderr, "Callback error:%s\n", lua_tostring(self->lua, -1));
      fprintf(stderr, "callback code:\n%s\n",callback->code);
      lua_pop(self->lua, 1);  /* pop error message from the stack */
      exit(1);
    }
  }
}

static void _exec_callback(turing_machine_t * self, callback_t * callback) {
  if(callback && self->callbacks_enabled) {
    int err=luaL_dostring(self->lua,callback->code);
    if (err) {
      fprintf(stderr, "Callback error:%s\n", lua_tostring(self->lua, -1));
      fprintf(stderr, "callback code:\n%s\n",callback->code);
      lua_pop(self->lua, 1);  /* pop error message from the stack */
      exit(1);
    }
  }
}

static void _assign_value_to_special_registers(turing_machine_t * self, int  idx, uint64_t value) {
  switch(idx) {
    case REG_HEAD_POSITION:
      //tape_set_position(self->tape,value);
      TD_CALL(self->tape,set_head_pos,value);
      break;
    default:
      printf("----<%d>\n",idx);
      g_assert(0 && "Invalid register index");
  }
}

static uint64_t  _extract_value_from_special_registers(turing_machine_t * self, int  idx) {
  switch(idx) {
    case REG_HEAD_POSITION:
      //return tape_get_position(self->tape);
      return TD_CALL(self->tape,get_head_pos);
    default:
      assert(0 && "Invalid register index");
  }
  return 0;
}

static void _assign_value_to_target(turing_machine_t * self, target_t tgt, uint64_t value) {
  int idx,from,to;

  assert(!TGT_IS_INVALID(tgt));

  idx = TGT_READ_INDX(tgt);
  from = TGT_READ_FROM(tgt);
  to = TGT_READ_TO(tgt);

  switch(TGT_READ_KIND(tgt)) {
    case TGT_VALUE_KIND_REG: 
    {
      bitset_t * bs;
      if(idx >= NUM_REGISTERS) {
        _assign_value_to_special_registers(self, idx, value);
      } else {
        int size = _GET_TGT_SIZE(tgt);
        assert(from == 0);
        assert(from <= to);
        //uint64_t mask = ((1 << self->registers[idx].size) - 1);
        uint64_t mask = _NBIT_MASK(size);
        self->registers[idx].size = size;
        self->registers[idx].value = value & mask;
        if(self->trace_level >= trace_normal) 
          printf("      assign r%d[%d:%d] <- 0x%llx\n",idx,from,to, self->registers[idx].value);
      }
      break;
    }
    case TGT_VALUE_KIND_CON:
    {
      assert(0); // cannot write to a constant
#if 0
      bitset_t * bs;
      assert(idx < self->used_constants);
      assert(from <= to);
      bs = self->constant_pool[idx];
      bs_set_from_value(bs, value, from, to);
#endif
      break;
    }
    case TGT_VALUE_KIND_STA:
      assert(from <= to);
      if(self->trace_level >= trace_normal) 
        printf("      assign s[%d:%d] <- 0x%llx\n",from,to,value);
      bs_set_from_value(self->state, value, from, to);
      break;

    case TGT_VALUE_KIND_INP:
      if(self->trace_level >= trace_normal) 
        printf("      assign i[%d:%d] <- 0x%llx\n",from,to,value);
      //tape_write(self->tape,value);
      TD_CALL(self->tape,write,value);
      break;
    default:
      assert(0 && "INTERNAL ERROR: Invalid target type");
  }
}


static uint64_t _extract_value_from_target(turing_machine_t * self, target_t tgt) {
  int idx,from,to;

  assert(!TGT_IS_INVALID(tgt));

  idx = TGT_READ_INDX(tgt);
  from = TGT_READ_FROM(tgt);
  to = TGT_READ_TO(tgt);

  switch(TGT_READ_KIND(tgt)) {
    case TGT_VALUE_KIND_REG: 
    {
      if(idx >= NUM_REGISTERS) 
        return _extract_value_from_special_registers(self, idx);

      assert(idx < NUM_REGISTERS);
      assert(from <= to);

      int nbits = _GET_TGT_SIZE(tgt);
      uint64_t mask = _NBIT_MASK(nbits);
      //printf("mask: %llx, value: %lld, orig: %llx\n",mask,(value&mask)>>from,value);
      assert(from == 0);
      return (self->registers[idx].value & mask); //  >> from;
    }
    case TGT_VALUE_KIND_CON:
    {
     if(self->trace_level >= trace_normal) 
        printf("      extract from CONST_%d[%d:%d] -> %llx\n",
            idx, from,to, cp_get_constant(&self->constant_pool,idx, from, to));
      return cp_get_constant(&self->constant_pool,idx, from, to);
    }
    case TGT_VALUE_KIND_STA:
      assert(from <= to);
      return bs_extract_bits(self->state,from,to);

    case TGT_VALUE_KIND_INP: 
      {
        //uint64_t value = tape_read(self->tape);
        uint64_t value = TD_CALL(self->tape,read); 
        int nbits = to - from + 1;
        uint64_t mask = ((1 << nbits) - 1) << from;
        //printf("mask: %llx, value: %lld, orig: %llx\n",mask,(value&mask)>>from,value);
        return (value & mask) >> from;
      }
    default:
      assert(0 && "Invalid target type");
  }
  return 0;
}

static  int _check_condition(turing_machine_t * self, target_t left, target_t rite) {
  assert(!TGT_IS_INVALID(left));
  assert(!TGT_IS_INVALID(rite));

  int res;

  uint64_t v_left = _extract_value_from_target(self,left);
  uint64_t v_rite = _extract_value_from_target(self,rite);
  res =  v_left == v_rite;

  if(self->trace_level == trace_verbose) {
    printf("    - checking "); tm_print_target(self,left); printf(" == ");
    tm_print_target(self,rite); printf("[%llx == %llx] -> %s\n",v_left,v_rite,res?"TRUE":"FALSE");
  }
  return res;
}

static int _check_conditions_for_entry(turing_machine_t * self, int entry) {
  int i_cond;
  int first_cond = self->entries[entry].cond_first_indx;
  int last_cond = self->entries[entry].cond_number + first_cond;
  int res;

  if(self->trace_level == trace_verbose)
    printf(" entry %d\n",entry);

  for(i_cond=first_cond,res=1; i_cond < last_cond; i_cond++) {
    if(!_check_condition(self, 
          self->conditions[i_cond].rite,
          self->conditions[i_cond].left)) {
      res = 0;
      break;
    } 
  }
  return res;
}

static void _execute_operation(turing_machine_t * self, int i_oper) {
    switch(self->operations[i_oper].op) {
      case tm_op_assign:
        {
          uint64_t value;
          value = _extract_value_from_target(self,self->operations[i_oper].left);
          _assign_value_to_target(self, self->operations[i_oper].result, value);
        }
        break;
      case tm_op_move_left:
        //tape_head_left(self->tape);
        TD_CALL(self->tape,move_head_left);
        if(self->trace_level >= trace_normal)
          //printf("      move left to %lld\n",tape_get_position(self->tape));
          printf("      move left to %lld\n",TD_CALL(self->tape,get_head_pos));
        break;
      case tm_op_move_rite:
        //tape_head_rite(self->tape);
        TD_CALL(self->tape,move_head_rite);
        if(self->trace_level >= trace_normal)
          printf("      move rite to %lld\n",TD_CALL(self->tape,get_head_pos));
        break;
      case tm_op_plus:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left+rite);
        }
        break;
      case tm_op_minus:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left-rite);
          if(self->trace_level >= trace_normal)
            printf("      subtract %lld - %lld -> %lld\n",left,rite,left-rite);
        }
        break;
      case tm_op_callback_execute:
        {
          int id = TGT_READ_INDX(self->operations[i_oper].result);
          assert(id >= 0 && id < self->n_callbacks);
          callback_t * callback = self->callbacks_vec[id];
          _exec_callback(self,callback);
        }
        break;

      case tm_op_write_at:
        {
          uint64_t addr = _extract_value_from_target(self,self->operations[i_oper].result);
          uint64_t value = _extract_value_from_target(self,self->operations[i_oper].left);

#if 0
          if(value <= 0x3ff) {
            printf("writing 0x%02llX at 0x%04llX\n",value,addr);
          }
#endif


          //tape_write_at(self->tape,addr,value);
          TD_CALL(self->tape,write_at,addr,value);
        }
        break;
      case tm_op_read_at:
        {
          assert(_GET_TGT_SIZE(self->operations[i_oper].result) == self->inp_bit_size);
          uint64_t addr = _extract_value_from_target(self,self->operations[i_oper].left);
          //uint64_t value = tape_read_at(self->tape,addr);
          uint64_t value = TD_CALL(self->tape,read_at,addr);
          _assign_value_to_target(self, self->operations[i_oper].result, value);
#if 0
          if(value <= 0x3ff) {
            printf("read 0x%02llX at 0x%04llX\n",value,addr);
          }
#endif
#if 0
        printf("RESULT: "); tgt_print(self->operations[i_oper].result); printf("\n");
        printf("LEFT  : "); tgt_print(self->operations[i_oper].left); printf("\n");
        printf("RITE  : "); tgt_print(self->operations[i_oper].rite); printf("\n");
        assert(0 && "Not implemented R");
#endif
        }
        break;
      case tm_op_compose:
        {
          target_t left_tgt = self->operations[i_oper].left;
          target_t rite_tgt = self->operations[i_oper].rite;
          uint64_t left = _extract_value_from_target(self,left_tgt);
          uint64_t rite = _extract_value_from_target(self,rite_tgt);
          uint64_t res;
          int size = _GET_TGT_SIZE(rite_tgt);
          res = (left << size) | rite;
          if(self->trace_level >= trace_normal)  {
            printf("      compose  "); tgt_print(self->operations[i_oper].result);
            printf( "(=%llx) <- %llx:%llx\n",res,left,rite);
          }
          _assign_value_to_target(self, self->operations[i_oper].result, res);
        }
        break;
       case tm_op_extend:
        {
            assert(TGT_IS_CON(self->operations[i_oper].rite));
            int left_size = _GET_TGT_SIZE(self->operations[i_oper].left);
            uint64_t left_value = _extract_value_from_target(self, self->operations[i_oper].left);
            uint64_t nbits = _extract_value_from_target(self, self->operations[i_oper].rite);
            assert(nbits > left_size); // this must be guaranteed by the parser
            _assign_value_to_target(self, self->operations[i_oper].result, left_value);
            break;
        }
       case tm_op_gt:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left > rite ? 1 : 0);
          break;
        }
       case tm_op_gte:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left >= rite ? 1 : 0);
          break;
        }
       case tm_op_lte:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left <= rite ? 1 : 0);
          break;
        }
       case tm_op_lt:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left < rite ? 1 : 0);
          break;
        }
       case tm_op_not_eq:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left != rite ? 1 : 0);
          if(self->trace_level >= trace_normal)
            printf("      %lld != %lld -> %d\n",left,rite,left!=rite ? 1 : 0);
          break;
        }
       case tm_op_eq:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left == rite ? 1 : 0);
          if(self->trace_level >= trace_normal)
            printf("      %lld == %lld -> %d\n",left,rite,left==rite ? 1 : 0);
          break;
        }
       case tm_op_and:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left & rite);
          if(self->trace_level >= trace_normal)
            printf("      %llx & %llx -> %llx\n",left,rite,left & rite);
          break;
        }
       case tm_op_or:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          _assign_value_to_target(self, self->operations[i_oper].result, left | rite);
          break;
        }
       case tm_op_arith_sl:
        {
          uint64_t left = _extract_value_from_target(self,self->operations[i_oper].left);
          uint64_t rite = _extract_value_from_target(self,self->operations[i_oper].rite);
          uint64_t res = left << rite;
          _assign_value_to_target(self, self->operations[i_oper].result, res);
          break;
        }
       case tm_op_extend_signed:
          {
            assert(TGT_IS_CON(self->operations[i_oper].rite));
            int left_size = _GET_TGT_SIZE(self->operations[i_oper].left);
            uint64_t left_value = _extract_value_from_target(self, self->operations[i_oper].left);
            uint64_t nbits = _extract_value_from_target(self, self->operations[i_oper].rite);
            int neg_bit = left_value & (1<<(left_size-1));

            assert(nbits > left_size); // this must be guaranteed by the parser

            if(neg_bit) {
              uint64_t mask = _NBIT_MASK(nbits - left_size) << left_size;
              _assign_value_to_target(self, self->operations[i_oper].result, mask | left_value);
            } else {
              _assign_value_to_target(self, self->operations[i_oper].result, left_value);
            }
            break;
          }
      default:
        printf("OP CODE: %d",self->operations[i_oper].op);
        assert(0 && "Not implemented");
    }
}

static void _execute_operations_for_entry(turing_machine_t * self, int entry) {
  int i_oper;
  int first_oper = self->entries[entry].oper_first_indx;
  int last_oper = self->entries[entry].oper_number + first_oper;
  self->executed_entry = entry;
  for(i_oper=first_oper; i_oper < last_oper; i_oper++) {
    _execute_operation(self,i_oper);
  }
  self->executed_entry = -1;
}

int tm_execute_step(turing_machine_t * self,struct callbacks * callbacks) {
  int res = 0;
  if(self->trace_level >= trace_normal) {
    if(self->sta_bit_size < 64) {
      printf("state is "); 
      bs_print(self->state); 
      printf(", ");
    }
    printf(" step %lld head position %lld, input is 0x%llx\n",
        self->n_steps,
        TD_CALL(self->tape,get_head_pos),TD_CALL(self->tape,read));
  }

  int i=0;
  for(i=0; i<self->used_entries && res == 0;) {
    switch(self->entries[i].type) {
      case et_macro:
        if(_check_conditions_for_entry(self,i)) {
          i++;
          _exec_callback(self,callbacks->on_cond_match);
        } else {
          assert(i<self->entries[i].oper_first_indx);
          i=self->entries[i].oper_first_indx;
          assert(i<=self->used_entries);
        }
        break;
      case et_normal:
        if(_check_conditions_for_entry(self,i)) {
          _exec_callback(self,callbacks->on_cond_match);
          _execute_operations_for_entry(self,i);
          res = 1;
          self->n_steps++;
          if(self->trace_level >= trace_normal) 
            printf("      executed entry %d\n",i);
          break;
        }
        i++;
        break;
      case et_goto:
        i=self->entries[i].oper_first_indx;
        break;
      case et_switch:
        {
          uint64_t value = _extract_value_from_target(self,self->entries[i].var);
          assert(value < self->entries[i].parts); // this is garanteed by the parser
          if(self->entries[i].part_indices[value] != -1) 
            i = self->entries[i].part_indices[value];
          else
            i=self->entries[i].oper_first_indx;
        }
        break;
      default:
        assert(0 && "INTERNAL ERROR: Invalid entry type");
    }
  }
  return res;
}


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


static int _lua_cb_halt(lua_State * lua) {
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  self->halted = 1;
  return 0;
}

static int _lua_cb_read_at(lua_State * lua) {
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  assert(lua == self->lua);
  int addr = luaL_checkinteger(lua, 1); 
  //uint64_t value = tape_read_at(self->tape,addr);
  uint64_t value = TD_CALL(self->tape,read_at,addr);
  lua_pushinteger(lua, value);
  return 1;
}

static int _lua_cb_get_number_of_steps(lua_State * lua) {
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  assert(lua == self->lua);
  lua_pushinteger(lua, self->n_steps);
  return 1;
}

static int _lua_cb_get_executed_entry(lua_State * lua) {
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  assert(lua == self->lua);
  lua_pushinteger(lua, self->executed_entry);
  return 1;
}

static int _lua_cb_get_head_position(lua_State * lua) {
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  assert(lua == self->lua);
  lua_pushinteger(lua, TD_CALL(self->tape, get_head_pos));
  return 1;
}
static int _lua_cb_get_alias(lua_State * lua) {
  const char * alias = luaL_checkstring(lua, 1); 
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  assert(lua == self->lua);
  target_t tgt = tm_get_alias(self, alias);
  if(TGT_IS_INVALID(tgt)) {
    luaL_error(lua, "invalid alias name ('%s')",alias);
    return 0;
  }
  lua_pushinteger(lua, _extract_value_from_target(self, tgt));
  return 1;
}

static int _lua_cb_get_state(lua_State * lua) {
  int n_args = lua_gettop(lua);
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  assert(lua == self->lua);

  if(n_args == 2) {
    target_t tgt;
    uint64_t value;

    int from = luaL_checkinteger(lua, 1); 
    int to = luaL_checkinteger(lua, 2); 

    TGT_WRITE_KIND(tgt,TGT_VALUE_KIND_STA);
    TGT_WRITE_FROM(tgt,from);
    TGT_WRITE_TO(tgt,to);

    if(!_CHECK_IF_STATE_TARGET_IS_VALID(self,tgt)) {
      luaL_error(lua, "invalid indices (from: %d, to: %d)",from,to);
      return 0;
    }

    value = _extract_value_from_target(self, tgt);
    lua_pushinteger(lua,value);
    return 1;

  } else if(n_args == 0) {
    target_t tgt;
    int max;
    uint64_t value;
    TGT_WRITE_KIND(tgt,TGT_VALUE_KIND_STA);
    TGT_WRITE_FROM(tgt,0);
    max = 63 > self->inp_bit_size? self->inp_bit_size : 63;
    TGT_WRITE_TO(tgt,max);
    value = _extract_value_from_target(self, tgt);
    lua_pushinteger(lua,value);
    return 1;
  } else {
    luaL_error(lua, "wrong number of args, it can be 0 either 2 (received %d)", n_args);
  }
  return 0;
}

static int _lua_cb_get_tape(lua_State * lua) {
  int n_args = lua_gettop(lua);
  turing_machine_t *  self = (turing_machine_t*)lua_touserdata(lua, lua_upvalueindex(1));
  assert(lua == self->lua);
  if(n_args == 2) {
    target_t tgt;
    uint64_t value;

    int from = luaL_checkinteger(lua, 1); 
    int to = luaL_checkinteger(lua, 2); 

    TGT_WRITE_KIND(tgt,TGT_VALUE_KIND_INP);
    TGT_WRITE_FROM(tgt,from);
    TGT_WRITE_TO(tgt,to);

    if(!_CHECK_IF_INP_TARGET_IS_VALID(self,tgt)) {
      luaL_error(lua, "invalid indices (from: %d, to: %d)",from,to);
      return 0;
    }
    value = _extract_value_from_target(self, tgt);
    lua_pushinteger(lua,value);
    return 1;
  } else if(n_args == 0) {
    target_t tgt;
    uint64_t value;

    int from = 0;
    int to = self->inp_bit_size;

    TGT_WRITE_KIND(tgt,TGT_VALUE_KIND_INP);
    TGT_WRITE_FROM(tgt,from);
    TGT_WRITE_TO(tgt,to);
    value = _extract_value_from_target(self, tgt);
    lua_pushinteger(lua,value);
    return 1;
  } else {
    luaL_error(lua, "wrong number of args, it can be either 2 or 0 (received %d)", n_args);
  }
  return 0;
}

static void _tm_init_lua(turing_machine_t * self) {
  if(self->lua) 
    lua_close(self->lua);
  self->lua = luaL_newstate();
  luaL_openlibs(self->lua);

  static const struct luaL_Reg funcs[] = {
    {"get_state", _lua_cb_get_state},
    {"get_tape", _lua_cb_get_tape},
    {"get_alias", _lua_cb_get_alias},
    {"get_number_of_steps", _lua_cb_get_number_of_steps},
    {"get_executed_entry", _lua_cb_get_executed_entry},
    {"get_head_position",_lua_cb_get_head_position},
    {"read_at",_lua_cb_read_at},
    {"halt",_lua_cb_halt},
    {0, 0}};

  luaL_newmetatable(self->lua, "luaL_TM");
  lua_pushlightuserdata(self->lua, self);
  luaL_setfuncs (self->lua, funcs, 1);
  lua_pushvalue(self->lua, -1);
  lua_setfield(self->lua, -1, "__index");
  lua_setglobal(self->lua, "TM");
}

void tm_init(turing_machine_t * self) {
  bzero(self,sizeof(*self));
	int i;
	for(i=1;i<=NUM_REGISTERS;i++) {
		tm_push_register(self,NUM_REGISTERS-i);
	}
  _tm_init_lua(self);

  self->entry_heap = expr_new_heap();

  //self->tape_device = c64ram_new(0x10000,8);
}

void tm_dump_constants(turing_machine_t * self) {
  int i;
  cp_dump(&self->constant_pool);
#if 0
  for(i=0;i<self->used_constants;i++) {
    printf(" - %d value=%llu, size: %d\n",
        i,
        bs_extract_bits(self->constant_pool[i],0,self->constant_pool[i]->size),
        self->constant_pool[i]->size);
  }
#endif
}

void tm_dump_states(turing_machine_t * self) {
  struct symbol_s * symb, * tmp;
  HASH_ITER(hh, self->states, symb, tmp) {
    //bitset_t * bs = self->constant_pool[symb->const_id];
    uint64_t value = cp_get_constant(&self->constant_pool,symb->const_id,
        0,
        cp_get_constant_size(&self->constant_pool,symb->const_id)-1);
    printf("  - '%s'=%llu (id=%d)\n",
        symb->name,
        value, //bs_extract_bits(bs,0,bs->size),
        symb->id);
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

int tm_add_callback(turing_machine_t * self, const char * name, const char * code) {
  callback_t * callback, * tmp;

  if(self->n_callbacks == MAX_CALLBACKS)
    return -2;

  if(name == 0) {
#define TMPL "callback_0000"
#define FMT  "callback_%04d"
    enum { max_size = sizeof(TMPL) };
    char tmpl[max_size];
    snprintf(tmpl,max_size,FMT,self->n_callbacks);
    name = strdup(tmpl);
#undef TMPL
#undef FMT
  }

  HASH_FIND_STR( self->callbacks, name,  tmp);
  if(tmp!=0) {
    printf("ERROR: alias '%s' already defined\n",name);
    return -1;
  }

  int id = self->n_callbacks++;
  callback = calloc(1,sizeof(*callback));
  callback->name = name;
  callback->code = code;
  callback->id = id;

  HASH_ADD_KEYPTR( hh, self->callbacks, callback->name, strlen(callback->name), callback );

  self->callbacks_vec[id] = callback;
  return id;
}

int tm_add_alias(turing_machine_t * self, const char * name, target_t tgt) {
  struct alias_s * alias, * tmp;

  HASH_FIND_STR( self->aliases, name,  tmp);
  if(tmp!=0) {
    printf("ERROR: alias '%s' already defined\n",name);
    return -1;
  }

  alias = calloc(1,sizeof(*alias));
  alias->name = name;
  alias->target = tgt;

  HASH_ADD_KEYPTR( hh, self->aliases, alias->name, strlen(alias->name), alias );
  return self->n_aliases++;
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

  HASH_ADD_KEYPTR( hh, self->states, state->name, strlen(state->name), state );
  return state->id;
}

void tm_finalize(turing_machine_t * self) {
  if(self->tape == 0) {
    int size = 64 * 1024;
    printf("Creating default tape with size %d %d\n",size,self->inp_bit_size);
    self->tape = tape_factory(0, size, self->inp_bit_size);
    assert(self->tape);
  }
}

void tm_init_from_file(turing_machine_t * self, const char * filename) {
  tm_init(self);
  if(parse_file(filename,self)) {
    exit(1);
  }
  tm_finalize(self);
}

target_t tm_get_alias(turing_machine_t * self, const char * name) {

  struct alias_s * alias;
  HASH_FIND_STR( self->aliases, name, alias);

  if(alias) 
    return alias->target;
  return TGT_INVALID;
}

int tm_find_callback(turing_machine_t * self, const char * name) {
  callback_t * callback;
  HASH_FIND_STR( self->callbacks, name, callback);

  if(callback) 
    return callback->id;
  return -1;;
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
  return cp_add_constant(&self->constant_pool,
      bs_extract_bits(value,0,value->size),value->size);
}

void tm_add_head_move(turing_machine_t * self, int op) {
  tm_add_operation(self,op,TGT_INVALID,TGT_INVALID,TGT_INVALID);
}

void tm_add_callback_execute(turing_machine_t * self, int id) {
  target_t tgt;
  assert(id >= 0 && id < self->n_callbacks);
  TGT_WRITE_INDX(tgt,id);
  tm_add_operation(self,tm_op_callback_execute,tgt,TGT_INVALID,TGT_INVALID);
}

void tm_push_entry(turing_machine_t * self) {
  int ent_idx = ++self->used_entries;

  self->entries[ent_idx-1].type = et_macro;

  self->entry_stck[self->entry_stck_ptr ++] = ent_idx-1;
  assert(self->entry_stck_ptr<=ENT_MAX_DEPTH);

  self->entries[ent_idx].level = self->entry_stck_ptr;
  self->entries[ent_idx].oper_first_indx = self->used_operations;
  self->entries[ent_idx].oper_number = 0;

  self->entries[ent_idx].cond_first_indx = self->used_conditions;
  self->entries[ent_idx].cond_number = 0;
}

void tm_pop_entry(turing_machine_t * self) {
  assert(self->entry_stck_ptr > 0);
  self->entry_stck_ptr --;
  assert( self->entry_stck_ptr >= 0);
  int ent_idx = self->entry_stck[self->entry_stck_ptr];
  self->entries[ent_idx].oper_first_indx = self->used_entries;
  self->entries[ent_idx].level = self->entry_stck_ptr;
}

void tm_table_close_entry(turing_machine_t * self,const char * descr) {
  int ent_idx = ++self->used_entries;

  assert(ent_idx < MAX_ENTRIES);
  assert(self->entries[ent_idx-1].oper_first_indx + 
          self->entries[ent_idx-1].oper_number == self->used_operations);
  assert( self->entries[ent_idx-1].cond_first_indx + 
    self->entries[ent_idx-1].cond_number == self->used_conditions);

  self->entries[ent_idx-1].level = self->entry_stck_ptr;
  self->entries[ent_idx-1].descr = descr;

  self->entries[ent_idx].oper_first_indx = self->used_operations;
  self->entries[ent_idx].oper_number = 0;

  self->entries[ent_idx].cond_first_indx = self->used_conditions;
  self->entries[ent_idx].cond_number = 0;
}

static int tm_add_operation(turing_machine_t * self, uint8_t op, target_t res, target_t left, target_t rite) {
  int oper_idx =  self->entries[self->used_entries].oper_first_indx + 
                  self->entries[self->used_entries].oper_number++;
  assert(self->used_operations < MAX_OPERATIONS);
  assert(oper_idx == self->used_operations);
  self->used_operations++;

  int size_left = TGT_READ_TO(left) - TGT_READ_FROM(left) + 1;
  int size_rite = TGT_READ_TO(rite) - TGT_READ_FROM(rite) + 1;
  int size_res = TGT_READ_TO(res) - TGT_READ_FROM(res) + 1;
  int size_max;

  size_max = size_left;

  if(!TGT_IS_INVALID(size_rite) && size_max < size_rite)
    size_max = size_rite;

  assert(size_left >= 0); // this should be garanteed by parser
  assert(size_rite >= 0); // this should be garanteed by parser
  assert((TGT_IS_INVALID(left) && TGT_IS_INVALID(rite)) || size_res >= 0); 
  //assert((op == tm_op_write_at) || (TGT_IS_INVALID(left) && TGT_IS_INVALID(rite)) || size_res >= size_max); 

  self->operations[oper_idx].op = op;
  self->operations[oper_idx].result = res;
  self->operations[oper_idx].left = left;
  self->operations[oper_idx].rite = rite;

#if 0
  printf("@@ ADDED OP:%d RES:",op); tgt_print(res); printf(" LEFT:"); tgt_print(left); printf(" RITE:"); tgt_print(rite); printf("\n");
#endif

  return oper_idx;
}

static int tm_add_to_op_stack(turing_machine_t * self, uint8_t op, target_t res, target_t left, target_t rite) {
  int oper_idx =  self->op_stack_ptr++;
  assert(oper_idx < MAX_OPERATIONS);
  self->op_stack[oper_idx].op = op;
  self->op_stack[oper_idx].result = res;
  self->op_stack[oper_idx].left = left;
  self->op_stack[oper_idx].rite = rite;
  return oper_idx;
}

target_t tm_add_operation_tree_node(turing_machine_t * self, uint8_t op, target_t left, target_t rite)  {
  int oper_idx;
  int n_registers;

  int n_operations = 1;
  if(TGT_IS_REG(left)) 
    n_operations += TGT_READ_FROM(left);

  if(TGT_IS_REG(rite)) 
    n_operations += TGT_READ_FROM(rite);

  oper_idx = tm_add_to_op_stack(self, op, 0, left, rite);

  TGT_INIT(self->op_stack[oper_idx].result,
    TGT_VALUE_KIND_REG,
    oper_idx,
    n_operations,0);

  return self->op_stack[oper_idx].result;
}

static const char * _get_oper_label(int op) {
  switch(op) {
    case tm_op_assign: return "assign";
    case tm_op_not:    return "not";
    case tm_op_and:    return "and";
    case tm_op_or:     return "or";
    case tm_op_plus:   return "plus";
    case tm_op_minus:  return "minus";
    case tm_op_move_left:   return "move_left";
    case tm_op_move_rite:   return "move_rite";
    case tm_op_arith_sl:   return "arit_shift_left";
    case tm_op_arith_sr:   return "arit_shift_rite";
    case tm_op_read_at:  return "read_at";
    case tm_op_write_at: return "write_at";
    case tm_op_extend_signed: return "extend_signed";
    case tm_op_eq: return "equ";
    case tm_op_not_eq: return "not_eq";
    case tm_op_extend: return "extend";
    case tm_op_lt: return "less_than";
    case tm_op_gt: return "greater_than";
    default:  printf("<<<%d>>>\n",op);         assert(0);
  }
  return 0;
}


/*
Sethi-Ullman algorithm

generate(T) =
 	if T is a leaf write ``load top(), T''
 	if T is an internal node with children l and r then
 	if regs(r) = 0 then { generate(l); write ``op top(), r'' }
 	if regs(l ) > = regs(r)
 	then {	
    generate(l)
 	 	R := pop()
 	 	generate(r)
 	 	write ``op R, top()''
 	 	push(R) 
  }
 	if regs(l ) < regs(r)
 	then 
  {	swap the top two elements of the stack
 	 	generate(r)
 	 	R := pop()
 	 	generate(l)
 	 	write ``op top(), R''
 	 	push(R)
 	 	swap the top two elements of the stack 
  }
*/

#define _GET_REG_NUMBER(tgt) (TGT_IS_REG(tgt)?TGT_READ_FROM(tgt):0)

#define FREE_ANY_REGISTER(tm,a,b) do {\
  if(TGT_READ_KIND(a) == TGT_VALUE_KIND_REG && !TGT_IS_SPECIAL_REG(a)) {\
    tm_push_register(tm,TGT_READ_INDX(a));\
  }\
  if(TGT_READ_KIND(b) == TGT_VALUE_KIND_REG && !TGT_IS_SPECIAL_REG(b)) {\
    tm_push_register(tm,TGT_READ_INDX(b));\
  }\
} while(0)


static target_t _check_and_adjust_sizes(turing_machine_t * self,int op, target_t res, target_t left, target_t rite) {
  int max;

  // TODO: reorganize this function to handle different 
  // combination of operand/sizes according to op.
  // the starting point is the below switch stmt.
  // to allow a smooth transition between the current implementation
  // and the final one, below you can see the 'final' switch
  // and a default case jumping to old implementation
  // for all cases not handled yet.

  {
    switch(op) {
      case tm_op_gt:
      case tm_op_lt:
      case tm_op_gte:
      case tm_op_lte:
      case tm_op_eq:
      case tm_op_not_eq:
        {

          int left_size = _GET_TGT_SIZE(left);
          int rite_size = _GET_TGT_SIZE(rite);
          if(TGT_IS_REG(res)) {
            TGT_WRITE_FROM(res,0);
            TGT_WRITE_TO(res,0);
            return res;
          } else {
            if(_GET_TGT_SIZE(res) != 1) {
              printf("ERROR: invalid operand size\n");
              exit(1);
            }
          }
          return res;
        }
      case tm_op_write_at:
        {
          //int value_size = TGT_READ_TO(left) - TGT_READ_FROM(left) + 1;
          int value_size = _GET_TGT_SIZE(left);
          if(value_size > self->inp_bit_size) 
            return TGT_INVALID;
          return res;
        }
      case tm_op_read_at:
        {
          int value_size = self->inp_bit_size;
          if(TGT_IS_REG(res)) {
            TGT_WRITE_FROM(res,0);
            TGT_WRITE_TO(res,value_size-1);
            return res;
          } else {
            if(_GET_TGT_SIZE(res) != value_size) {
              printf("ERROR: wqwwq Illegal size of operands\n");
              exit(1);
            }
            return res;
          }
        }
      case tm_op_compose:
        {
          int left_size = _GET_TGT_SIZE(left); //TGT_READ_TO(left) - TGT_READ_FROM(left) + 1;
          int rite_size = _GET_TGT_SIZE(rite); //TGT_READ_TO(rite) - TGT_READ_FROM(rite) + 1;
          if(TGT_IS_REG(res)) { // we can adjust !
            TGT_WRITE_FROM(res,0);
            TGT_WRITE_TO(res,left_size + rite_size - 1);
            return res;
          } else {
            //assert(left_size + rite_size == TGT_READ_TO(res) - TGT_READ_FROM(res) + 1);
            assert(left_size + rite_size == _GET_TGT_SIZE(res));
          }

        }
        assert(0);
      case tm_op_extend_signed:
      case tm_op_extend:
        assert(TGT_IS_CON(rite)); // this must be guaranteed bz the parser
        if(TGT_IS_REG(res)) {
          uint64_t value = _extract_value_from_target(self,rite);
          assert(value <= 32);
          TGT_WRITE_FROM(res,0);
          TGT_WRITE_TO(res,value-1);
          return res;
        } else {
          uint64_t value = _extract_value_from_target(self,rite);
          uint64_t osize = _GET_TGT_SIZE(res);
          if(value != osize) {
            printf("iii Illegal size of operands\n");
            exit(1);
          }
          return res;
        }
        break;

      /* operators that want same size on left and result,
         don't care about size of rite
      */
      case tm_op_arith_sr:
      case tm_op_arith_sl:
        {
          int left_size = _GET_TGT_SIZE(left);
          if(TGT_IS_REG(res)) {
            TGT_WRITE_FROM(res,0);
            TGT_WRITE_TO(res,left_size-1);
          } else {
            if(_GET_TGT_SIZE(res) != left_size) {
              printf("ooo Illegal size of operands\n");
              exit(1);
            }
          }
          return res;
        }
        break;

      /* operators that wants the same size on all the three */
      case tm_op_and:
      case tm_op_or:
        {
          int left_size = _GET_TGT_SIZE(left);
          int rite_size = _GET_TGT_SIZE(rite);
          if(left_size != rite_size) {
            printf("Illegal size of operands\n");
            exit(1);
          }
          if(TGT_IS_REG(res)) {
            TGT_WRITE_FROM(res,0);
            TGT_WRITE_TO(res,left_size-1);
          } else {
            if(_GET_TGT_SIZE(res) != left_size) {
              printf("wqwq Illegal size of operands\n");
              exit(1);
            }
          }
          return res;
        }

      case tm_op_logical_and:
      case tm_op_xor: 
        if(TGT_IS_REG(res)) {
          TGT_WRITE_FROM(res,0);
          TGT_WRITE_TO(res,0);
        } else {
          if(_GET_TGT_SIZE(res) != 1) {
              printf("wqwqq Illegal size of operands\n");
              exit(1);
          }
        }
        return res;;

      default:
        goto old_impl;
    }
    assert(0);
  }

old_impl:
  if(!TGT_IS_INVALID(left)) {
    int size_left = _GET_TGT_SIZE(left); //TGT_READ_TO(left) - TGT_READ_FROM(left) + 1;
    max = size_left;
    if(max > 64) {
      fprintf(stderr,"ERROR: left operand too big (max 64 bits)\n");
      exit(1);
    }
  }

  if(!TGT_IS_INVALID(rite)) {
    int size_rite = _GET_TGT_SIZE(rite); //TGT_READ_TO(rite) - TGT_READ_FROM(rite) + 1;
    max = max < size_rite ? size_rite : max;
    if(size_rite > 64) {
      fprintf(stderr,"ERROR: rite operand too big (max 64 bits) "); tgt_print(rite); printf("\n");
      exit(1);
    }
  }

  //printf("MAX SIZE IS %d\n",max);

  if(TGT_IS_REG(res)) {
    TGT_WRITE_FROM(res,0);
    TGT_WRITE_TO(res,max-1);
  } else {
    int size_res = _GET_TGT_SIZE(res); //TGT_READ_TO(res) - TGT_READ_FROM(res) + 1;
    if(size_res < max) {
      printf("1-"); tgt_print(res); printf("\n");
      printf("2-"); tgt_print(left); printf("\n");
      printf("3-"); tgt_print(rite); printf("\n");
      fprintf(stderr,"ERROR: result size  not compatible with operands\n");
      exit(1);
    }
  }
  return res;
}

static target_t _visit_op_node(turing_machine_t * self, target_t node, int level) {
  if(TGT_IS_REG(node)) { // in this case node is internal (not a leaf)
    int oper_idx = TGT_READ_INDX(node);
    int n_regs_left = _GET_REG_NUMBER(self->op_stack[oper_idx].left);
    int n_regs_rite = _GET_REG_NUMBER(self->op_stack[oper_idx].rite);
    target_t left,rite,res;
		if(n_regs_left >= n_regs_rite) {
      int reg_n;
      left = _visit_op_node(self,self->op_stack[oper_idx].left,level+1);
      if(left == TGT_INVALID)
        return left;
      rite = _visit_op_node(self,self->op_stack[oper_idx].rite,level+1);
      if(rite == TGT_INVALID)
        return rite;
      reg_n = tm_pop_register(self);
      TGT_INIT(res,TGT_VALUE_KIND_REG,reg_n,0,2);
      res = _check_and_adjust_sizes(self,self->op_stack[oper_idx].op,res,left,rite);
      int o =  tm_add_operation(self, self->op_stack[oper_idx].op, res,left,rite );
      FREE_ANY_REGISTER(self,left,rite);
		} else { //if(n_regs_left < n_regs_rite) {
      int reg_n;
      rite = _visit_op_node(self,self->op_stack[oper_idx].rite,level+1);
      if(rite == TGT_INVALID)
        return rite;
      left = _visit_op_node(self,self->op_stack[oper_idx].left,level+1);
      if(left == TGT_INVALID)
        return left;
      reg_n = tm_pop_register(self);
      TGT_INIT(res,TGT_VALUE_KIND_REG,reg_n,0,2);
      res = _check_and_adjust_sizes(self,self->op_stack[oper_idx].op,res,left,rite);
      tm_add_operation(self, self->op_stack[oper_idx].op,res, left,rite);
      FREE_ANY_REGISTER(self,left,rite);
		} 
		return res;
  } else {
    if(TGT_IS_STA(node) && !TGT_IS_INVALID(node)) {
      int idx = TGT_READ_INDX(node);
      if(idx != 0) {
        TGT_INIT(node,TGT_VALUE_KIND_REG, idx,0,15);
      }
    }
		return node;
  }
  assert(0);
}

static void _dump_not_compiled_tree(turing_machine_t * self,target_t node,int level) {
  if(TGT_IS_REG(node)) {
    int oper_idx = TGT_READ_INDX(node);
    indent(level); printf("op:%d\n", self->op_stack[oper_idx].op);
    indent(level); printf("left:\n");
    _dump_not_compiled_tree(self,self->op_stack[oper_idx].left,level+1);
    indent(level); printf("rite:\n");
    _dump_not_compiled_tree(self,self->op_stack[oper_idx].left,level+1);
   } else {
     indent(level); printf("tgt:"); tgt_print(node); printf("\n");
   }

}  

#define _POP_N_TGT(_slf,n) do {\
  assert(_slf->target_stack_ptr >= n);\
  _slf->target_stack_ptr -= n;\
} while(0)

int tm_compile_operation_tree_result_from_stack(turing_machine_t * self, int start, target_t value) {
  // COMPILE THE OP TREE
  target_t result = _visit_op_node(self,value,0);

  if(result == TGT_INVALID) 
    return ERR_WRONG_OPERANDS_SIZE;

  int end = self->target_stack_ptr;
  self->op_stack_ptr = 0;


  // CHECK TOTAL SIZE
  int n_el = end - start;
  int i;
  int res_size = _GET_TGT_SIZE(result);
  int tot_size;


  for(i=start,tot_size=0;i<end;i++) {
    tot_size += _GET_TGT_SIZE(self->target_stack[i]);
  }

  if(res_size < tot_size) {
    switch(TGT_READ_KIND(result)) {
      case TGT_VALUE_KIND_REG:
      case TGT_VALUE_KIND_CON:
        assert(TGT_READ_FROM(result) == 0);
        TGT_WRITE_TO(result,tot_size-1);
        res_size = _GET_TGT_SIZE(result);
        break;
      default:
        printf("-------------------> RESULT "); tgt_print(result); printf("\n");
        printf("%d %d\n",TGT_VALUE_KIND_CON,TGT_READ_KIND(result));
        printf("%d\n",TGT_VALUE_KIND_CON==TGT_READ_KIND(result));
        assert(0);
    }
  }

  if(tot_size != res_size) {
    printf("Invalid size in assignment:\n");
    printf("Result size: %d\n",res_size);
    printf("Total assigneed  size: %d\n",tot_size);
  }
  assert(tot_size == res_size); // TODO this must not be an assert
  int from = TGT_READ_TO(result) + 1; 
  int to;

  for(i=start;i<end;i++) {
    target_t assignee = self->target_stack[i];
    target_t tgt = result;
    to = from - 1;
    from = to - _GET_TGT_SIZE(assignee) + 1;
    TGT_WRITE_FROM(tgt,from); TGT_WRITE_TO(tgt,to);
    tm_add_operation(self,tm_op_assign,assignee,tgt,TGT_INVALID);
  }
  FREE_ANY_REGISTER(self,result,TGT_INVALID);
  _POP_N_TGT(self,n_el);
  assert(self->alloc_reg_ptr == 20);
  return 0;
}

int tm_compile_operation_tree(turing_machine_t * self, int assign_operator,target_t assignee, target_t rite)  {
  target_t tgt = _visit_op_node(self,rite,0);
  if(tgt == TGT_INVALID) 
    return ERR_WRONG_OPERANDS_SIZE;
  self->op_stack_ptr = 0;
  assignee = _check_and_adjust_sizes(self,assign_operator,assignee,rite,TGT_INVALID);
  tm_add_operation(self,assign_operator,assignee,tgt,TGT_INVALID);
  FREE_ANY_REGISTER(self,tgt,TGT_INVALID);
  return 0;
}

target_t tm_compile_operation_tree_and_get_result(turing_machine_t * self, target_t rite)  {
  //_dump_not_compiled_tree(self,rite,0);
  target_t tgt = _visit_op_node(self,rite,0);
  self->op_stack_ptr = 0;
  return tgt;
}

void tm_add_condition(turing_machine_t * self, target_t left, target_t rite, void * data) {
  int cond_idx =  self->entries[self->used_entries].cond_first_indx + 
    self->entries[self->used_entries].cond_number++;
  assert(self->used_conditions < MAX_CONDITIONS);

  if(cond_idx != self->used_conditions) {
    printf("---->COND_IDX: %d\n",self->used_conditions);
  }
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

static void __tm_push_register(turing_machine_t * self, int reg) {
  assert(reg >= 0 && reg < NUM_REGISTERS);
	self->alloc_reg_stack[self->alloc_reg_ptr++] = reg;
}

static int __tm_pop_register(turing_machine_t * self) {
  assert(self->alloc_reg_ptr);
	int reg= self->alloc_reg_stack[--self->alloc_reg_ptr];
	return reg;
}


void tm_print_target(turing_machine_t * self, int target) {
  int idx;
  if(target == TGT_INVALID) {
    printf("TGT_INVALID");
    return;
  }
  tgt_print(target); printf(" ");
  idx = TGT_READ_INDX(target);
  switch(TGT_READ_KIND(target)) {
    case TGT_VALUE_KIND_REG:
      assert(idx < NUM_REGISTERS);
      printf("%llu", _extract_value_from_target(self, target));
      break;
    case TGT_VALUE_KIND_CON:
#if 0
      assert(idx < self->used_constants);
      bs_print(self->constant_pool[idx]);
#endif
      printf("%llu", cp_get_constant(&self->constant_pool,idx,0,cp_get_constant_size(&self->constant_pool,idx)-1));
      break;
    case TGT_VALUE_KIND_STA:
      printf("%llu", _extract_value_from_target(self, target));
      break;
    case TGT_VALUE_KIND_INP:
      //tgt_print(target);
      printf("%llu", _extract_value_from_target(self, target));
      break;
  }
}


void tm_print_condition(turing_machine_t * self, int i) {
  assert(i>=0 && i<self->used_conditions);
  printf("[%03x] condition: left: ",i); tgt_print(self->conditions[i].left);
  printf("  rite: "); tgt_print(self->conditions[i].rite);

}

void tm_print_operation(turing_machine_t * self, int i) {
  assert(i>=0 && i<self->used_operations);
  printf("[%04d] opcode: %02x ",
      i,self->operations[i].op); 

  switch(self->operations[i].op) {
    case tm_op_and: printf("'and' "); break;
    case tm_op_or: printf("'or' "); break;
    case tm_op_assign: printf("'assign' "); break;
    case tm_op_move_left: printf("'move_left' "); break;
    case tm_op_move_rite: printf("'move_rite' "); break;
    case tm_op_plus: printf("'+' "); break;
    case tm_op_minus: printf("'-' "); break;
    case tm_op_arith_sl: printf("'<<' "); break;
    case tm_op_arith_sr: printf("'>>' "); break;
    case tm_op_callback_execute: printf("'exec' "); break;
    case tm_op_write_at: printf("'write_at' "); break;
    case tm_op_compose: printf("'compose' "); break;
    case tm_op_extend_signed: printf("'extend_signed' "); break;
    case tm_op_extend: printf("'extend' "); break;
    case tm_op_read_at: printf("'read_at' "); break;
    case tm_op_lt: printf("'lesser_than' "); break;
    case tm_op_lte: printf("'lesser_equal' "); break;
    case tm_op_gt: printf("'greater_than' "); break;
    case tm_op_gte: printf("'greater_equal' "); break;
    case tm_op_eq: printf("'equal' "); break;
    case tm_op_not_eq: printf("'not  equal' "); break;
    default: printf("---> %d <----\n",self->operations[i].op);  assert(0); break;
  }

  if(self->operations[i].result != TGT_INVALID) {
    printf("- result ");
    tgt_print(self->operations[i].result);

    printf(" <- ");
    tgt_print(self->operations[i].left); 
    //tm_print_target(self,self->operations[i].left);
    if(self->operations[i].rite != TGT_INVALID) {
      printf(","); tgt_print(self->operations[i].rite);
      //printf(","); tm_print_target(self,self->operations[i].rite);
    }
  }
}


static const char * _get_entry_type_string(int i) {
  switch(i) {
    case et_normal:
      return "normal";
    case et_macro:
      return "macro";
    case et_switch:
      return "switch";
    case et_goto:
      return "goto";
    default:
      assert(0);
  }
  return 0;
}

void  tm_dump_machine(turing_machine_t * self) {
  printf("Machine: '%s'\n",self->name);

  // print named states
  tm_dump_states(self);

  tm_dump_constants(self);

  // print names inputs

  printf("TABLE:\n");
  int i,j;
  int first_j,last_j;
  for(i=0;i<self->used_entries;i++) {
    int level = self->entries[i].level;
    indent(level);
    printf("[%02d] level: %d, # conds: %d, # opers: %d, type:  %s",
        i,self->entries[i].level,
        self->entries[i].cond_number,
        self->entries[i].oper_number,
        _get_entry_type_string(self->entries[i].type));
    if(self->entries[i].type == et_macro) 
      printf(", next is %d\n",self->entries[i].oper_first_indx);
    else if(self->entries[i].type == et_goto) {
      printf(", next is %d\n",self->entries[i].oper_first_indx);
    } else if(self->entries[i].type == et_switch) {
      printf(" n entries: %d",
          self->entries[i].parts);
      printf(", next is %d, first is %d\n",
          self->entries[i].oper_first_indx,
          self->entries[i].cond_first_indx);
      int j;
      printf("      on "); tgt_print(self->entries[i].var); printf("\n");
      for(j=0; j<self->entries[i].parts; j++) {
         if(j%4 == 0)
           printf("      ");
         printf("%3d -> %3d ",j,self->entries[i].part_indices[j]);
         if(j%4 == 3)
           printf("\n");
      }
      if(j%4 != 0) 
        printf("\n");
    }
    else
      printf("\n");
    indent(level);
    first_j = self->entries[i].cond_first_indx;
    last_j = self->entries[i].cond_first_indx + self->entries[i].cond_number;
    for(j=first_j;j<last_j;j++)  {
      indent(level);
      printf("    "); tm_print_condition(self,j); printf("\n");
    }
    indent(level);

    if(self->entries[i].oper_number) {
      indent(level);
      first_j = self->entries[i].oper_first_indx;
      last_j = self->entries[i].oper_first_indx + self->entries[i].oper_number;
      for(j=first_j;j<last_j;j++)  {
        indent(level);
        printf("    "); tm_print_operation(self,j); printf("\n");
      }
      indent(level);
    }
  }
}


static callback_t * _load_callback(turing_machine_t * self,const char * name) {
  int idx = tm_find_callback(self, name);
  callback_t * callback = 0;
  assert(idx == -1 || (idx >= 0 && idx < self->n_callbacks));
  if(idx!=-1) 
    callback = self->callbacks_vec[idx];
  return callback;
}



#if 0
struct  sigaction {
  union   __sigaction_u __sigaction_u;  /* signal handler */
  sigset_t sa_mask;               /* signal mask to apply */
  int     sa_flags;               /* see signal options below */
};

int
  sigaction(int sig, const struct sigaction *restrict act,
                       struct sigaction *restrict oact);
#endif


static struct sigaction new_action, old_action;
static int   ctrlc_seen = 0;

void sigint_handler(int signid) {
  if(ctrlc_seen)  // 
    exit(1);
  ctrlc_seen = 1;
}


static void install_signal_handler() {
  /* Set up the structure to specify the new action. */
  new_action.sa_handler = sigint_handler;
  sigemptyset (&new_action.sa_mask);
  new_action.sa_flags = 0;

  ctrlc_seen = 0;

  sigaction (SIGINT, NULL, &old_action);
  if (old_action.sa_handler != SIG_IGN)
    sigaction (SIGINT, &new_action, NULL);
  sigaction (SIGHUP, NULL, &old_action);
#if 0
  if (old_action.sa_handler != SIG_IGN)
    sigaction (SIGHUP, &new_action, NULL);
  sigaction (SIGTERM, NULL, &old_action);
  if (old_action.sa_handler != SIG_IGN)
    sigaction (SIGTERM, &new_action, NULL);
#endif
}

static void restore_signal_handler() {
 
}

int tm_run(turing_machine_t * self,uint64_t max_steps) {

  struct callbacks callbacks;

  callbacks.pre_step = _load_callback(self, "$on_step_begin");
  callbacks.post_step = _load_callback(self, "$on_step_end");
  callbacks.on_cond_match = _load_callback(self, "$on_cond_match");
  callbacks.on_state_not_defined = _load_callback(self, "$on_state_not_defined");
  callbacks.on_interrupt = _load_callback(self, "$on_interrupt");

  self->halted = 0;

  install_signal_handler();

  while(max_steps == -1 || self->n_steps < max_steps)  {
    if(ctrlc_seen) {
      printf("CTRL-C captured\n");
      _exec_callback_not_maskable(self,callbacks.on_interrupt);
      ctrlc_seen = 0;
      self->halted = 1;
      if(self->halted)
        break;
    }
    _exec_callback(self,callbacks.pre_step);
    if(!tm_execute_step(self,&callbacks)) {
      _exec_callback_not_maskable(self,callbacks.on_state_not_defined);
      self->halted = 1;
      break;
    }
    if(self->halted)
      break;
    _exec_callback(self,callbacks.post_step);
  }
  restore_signal_handler();
  printf("\n\n\n");
  printf("Executed #steps:  %lld\n",self->n_steps);
  printf("------\n");
  return self->n_steps;
}

#define SWITCH_ARRAY_PTR(ent) \
  ((ent).part_indices)

#define PUSH_SWITH_STMT(_slf,idx) \
  (_slf)->switch_stmts[++_slf->switch_stmts_ptr] = idx

#define TOP_SWITH_STMT(_slf) \
  ((_slf)->switch_stmts[_slf->switch_stmts_ptr]) 

#define POP_SWITH_STMT(_slf) \
  ((_slf)->switch_stmts[_slf->switch_stmts_ptr--]) 

int tm_compile_operation_begin_switch(turing_machine_t * self, target_t var)  {
  int n_entries = 1 << (_GET_TGT_SIZE(var));
  int idx = self->used_entries ++;
  self->entries[idx].type = et_switch;
  self->entries[idx].parts = n_entries;
  self->entries[idx].var = var;
  self->entries[idx].cond_first_indx = self->used_entries;
  self->entries[idx].oper_first_indx = self->used_entries;
  SWITCH_ARRAY_PTR(self->entries[idx]) = malloc(n_entries*sizeof(uint64_t));
  memset(SWITCH_ARRAY_PTR(self->entries[idx]),0xff,n_entries*sizeof(uint64_t));

  PUSH_SWITH_STMT(self,idx);
  _prepare_entry(self, self->used_entries);

  return idx;
}

void tm_compile_operation_end_switch(turing_machine_t * self) {
  int idx = POP_SWITH_STMT(self);
  int i;
  for(i=self->entries[idx].cond_first_indx; i < self->entries[idx].oper_first_indx; i++) {
    if(self->entries[i].type == et_goto && 
      self->entries[i].oper_first_indx == idx) 
      self->entries[i].oper_first_indx = self->entries[idx].oper_first_indx;
  }
}

int tm_compile_operation_add_to_switch(turing_machine_t * self, target_t _const) {
  int idx = TOP_SWITH_STMT(self);
  assert(TGT_IS_CON(_const));
  uint64_t value = _extract_value_from_target(self,_const);
  if(value > self->entries[idx].parts) {
    return -1;
  }
  self->entries[idx].part_indices[value] = self->entries[idx].oper_first_indx;
  self->entries[idx].oper_first_indx = self->used_entries + 1;

  // goto entry
  int goto_idx = self->used_entries++;
  self->entries[goto_idx].type = et_goto;
  self->entries[goto_idx].oper_first_indx = idx;

  // preprare next entry
  _prepare_entry(self, self->used_entries);
  return 0;
}

static void _prepare_entry(turing_machine_t * self, int idx) {
  self->entries[idx].level = self->entry_stck_ptr;
  self->entries[idx].oper_first_indx = self->used_operations;
  self->entries[idx].oper_number = 0;

  self->entries[idx].cond_first_indx = self->used_conditions;
  self->entries[idx].cond_number = 0;
}
