#ifndef EXPR_H
#define EXPR_H

#include <stdint.h>
#include "uthash.h"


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

  tm_op_last_op_type
};

// *** forward type declarations ***
typedef struct expr_node_s expr_node_t;
typedef uint32_t           target_t;

// *** TARGET ***
enum {
  TGT_MASK_KIND = 0xc0000000,
  TGT_SHFT_KIND = 30,
    TGT_VALUE_KIND_REG = 0,  // the value is referring to a register
    TGT_VALUE_KIND_CON = 1,  // the value is referring to a constant in the pool
    TGT_VALUE_KIND_STA = 2,  // the value is referring to the status variable
    TGT_VALUE_KIND_INP = 3,  // the value is referring to current input

  TGT_MASK_INDX = 0x3ff00000,
  TGT_SHFT_INDX = 20,

  TGT_MASK_FROM = 0x000ffc00,
  TGT_SHFT_FROM = 10,

  TGT_MASK_CON_INDX = 0x3ffffc00,
  TGT_SHFT_CON_INDX = 10,

  TGT_MASK_TO   = 0x000003ff,
  TGT_SHFT_TO   = 0,

  TGT_INVALID   = 0xbff00000
};

#define TGT_IS_REG(tgt) (TGT_READ_KIND(tgt) == TGT_VALUE_KIND_REG)
#define TGT_IS_CON(tgt) (TGT_READ_KIND(tgt) == TGT_VALUE_KIND_CON)
#define TGT_IS_STA(tgt) (TGT_READ_KIND(tgt) == TGT_VALUE_KIND_STA)
#define TGT_IS_INP(tgt) (TGT_READ_KIND(tgt) == TGT_VALUE_KIND_INP)

#define TGT_GET_TGT(_tgt) \
  (TGT_READ_TO(_tgt) - TGT_READ_FROM(_tgt) + 1)

#define TGT_READ(vle,msk,shft)       (((vle)&(msk))>>(shft))
#define TGT_WRITE(dst,src,msk,shft) ((dst)=(((dst)&~(msk))|(((src)<<(shft))&(msk))))

#define TGT_WRITE_KIND(dst,knd)      TGT_WRITE(dst,knd,TGT_MASK_KIND,TGT_SHFT_KIND)
#define TGT_READ_KIND(vle)           TGT_READ(vle,TGT_MASK_KIND,TGT_SHFT_KIND)

#define TGT_WRITE_INDX(dst,knd)      (TGT_IS_CON(dst)?    \
                                         TGT_WRITE(dst,knd,TGT_MASK_CON_INDX,TGT_SHFT_CON_INDX) :\
                                         TGT_WRITE(dst,knd,TGT_MASK_INDX,TGT_SHFT_INDX))
#define TGT_READ_INDX(vle)           (TGT_IS_CON(vle)? \
                                      TGT_READ(vle,TGT_MASK_CON_INDX,TGT_SHFT_CON_INDX) :\
                                      TGT_READ(vle,TGT_MASK_INDX,TGT_SHFT_INDX))

#define TGT_WRITE_FROM(dst,knd)      (TGT_IS_CON(dst)? 0 :\
                                       TGT_WRITE(dst,knd,TGT_MASK_FROM,TGT_SHFT_FROM))
#define TGT_READ_FROM(vle)           (TGT_IS_CON(vle)? 0 :\
                                      TGT_READ(vle,TGT_MASK_FROM,TGT_SHFT_FROM))

#define TGT_WRITE_TO(dst,knd)      TGT_WRITE(dst,knd,TGT_MASK_TO,TGT_SHFT_TO)
#define TGT_READ_TO(vle)           TGT_READ(vle,TGT_MASK_TO,TGT_SHFT_TO)

#if 0
#define TGT_WRITE_INDX(dst,knd)      TGT_WRITE(dst,knd,TGT_MASK_INDX,TGT_SHFT_INDX)
#define TGT_READ_INDX(vle)           TGT_READ(vle,TGT_MASK_INDX,TGT_SHFT_INDX)

#define TGT_WRITE_FROM(dst,knd)      TGT_WRITE(dst,knd,TGT_MASK_FROM,TGT_SHFT_FROM)
#define TGT_READ_FROM(vle)           TGT_READ(vle,TGT_MASK_FROM,TGT_SHFT_FROM)

#define TGT_WRITE_TO(dst,knd)      TGT_WRITE(dst,knd,TGT_MASK_TO,TGT_SHFT_TO)
#define TGT_READ_TO(vle)           TGT_READ(vle,TGT_MASK_TO,TGT_SHFT_TO)
#endif

#define TGT_INIT(tgt,kind,indx,from,to) \
  (TGT_WRITE_KIND(tgt,kind),\
   TGT_WRITE_INDX(tgt,indx),\
   TGT_WRITE_FROM(tgt,from),\
   TGT_WRITE_TO(tgt,to))


#define TGT_IS_INVALID(tgt) ((tgt) == TGT_INVALID)


void tgt_print(target_t tgt);


// ** BITSET **
typedef struct bitset_s         bitset_t;
struct bitset_s {
  int        size;
  int        alloc_size;
  uint8_t * data;
};

bitset_t * bs_new(int n_bit_sets);
bitset_t * bs_new_from_bin_string(const char * str);
bitset_t * bs_new_from_uint(unsigned int value);
void       bs_destroy(bitset_t *);
uint64_t   bs_extract_bits(bitset_t *, int from, int to);
void       bs_print(bitset_t *);
void       bs_print_with_debug(bitset_t *);
void       bs_print_hex(bitset_t * self);
void       bs_set_from_value(bitset_t *, uint64_t value, int from, int to);
void       bs_set_from_value_with_debug(bitset_t *, uint64_t value, int from, int to);
void       bs_set_bit(bitset_t *, int pos);
void       bs_clear_bit(bitset_t *, int pos);
int        bs_get_bit(bitset_t * self, int pos);


#endif
