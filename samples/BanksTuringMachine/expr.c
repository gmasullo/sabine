#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
#include <limits.h>
#include "expr.h"
#define BITMASK(b) (1 << ((b) % CHAR_BIT))
#define BITSLOT(b) ((b) / CHAR_BIT)
#define BITOFFSET(b) ((b) % CHAR_BIT)
#define BITSET(a, b) ((a)[BITSLOT(b)] |= BITMASK(b))
#define BITCLEAR(a, b) ((a)[BITSLOT(b)] &= ~BITMASK(b))
#define BITTEST(a, b) ((a)[BITSLOT(b)] & BITMASK(b))
#define BITNSLOTS(nb) ((nb + CHAR_BIT - 1) / CHAR_BIT)


uint64_t bs_extract_bits(bitset_t * self, int from, int to) {
  /*
     extract at most 64 bits from "from" bit to "to" bit
  */
  assert(from>=0);
  assert(to>=0);
  assert(from<=to);
  assert(to - from < 64);

  uint64_t value = 0;
  int i;

  int from_offset = BITOFFSET(from);
  int from_slot = BITSLOT(from);

  int to_offset = BITOFFSET(to);
  int to_slot = BITSLOT(to);

  if(from_offset == 0 && to_offset == 7) {
    // this is the fastest case:
    //   - the requested bits are byte aligned
    int delta = to_slot - from_slot;
    assert(delta >= 0 && delta <= 7);
    for(i=0;i<delta;i++) {
      int ii = from_slot + i;
      if(ii < self->alloc_size)
        value = (value<<8) | self->data[from_slot+i];
    }
  } else {
    // very slot implementation of not byte aligned
    // extract
    for(i=from;i<=to;i++) {
      if(i < self->size)
        value = (value<<1) | BITTEST(self->data,i)?1:0;
      else
        break;
    }
  }
  return value;
}

bitset_t * bs_new(int n_bit_sets) {
  bitset_t * self;

  self = calloc(1,sizeof(*self));
  self->size = n_bit_sets;
  self->alloc_size = BITNSLOTS(self->size);
  self->data = calloc(1,self->alloc_size);
  return self;
}

bitset_t * bs_new_from_uint(unsigned int value) {
  unsigned int digits;
  unsigned int backup;

  backup = value;
  digits=0;
  while(value) {
    digits++;
    value>>=1;
  }

  if(digits == 0)
    digits = 1;

  bitset_t * self = bs_new(digits);

  value = backup;
  digits = 0;
  while(value) {
    if(value & 0x1)
      BITSET(self->data, digits);
    digits++;
    value>>=1;
  }

  return self;
}

bitset_t * bs_new_from_bin_string(const char * str) {
  assert(str[0] == '0' && str[1] == 'b');
  int n_bits;
  bitset_t * self;
  n_bits = strlen(str) - 2;

  self = bs_new(n_bits);
  
  const char * p;
  for(p=str+2, n_bits--; *p; p++,n_bits--)  {
    assert(*p == '0' || *p == '1');
    if(*p == '1') 
      BITSET(self->data,n_bits);
  }
  return self;
}

void bs_print(bitset_t * self) {
  int i;
  for(i=self->size-1; i>=0; i--) {
    if(BITTEST(self->data, i)) 
      printf("1");
    else 
      printf("0");
  }
}

void tgt_print(target_t tgt) {
  if(tgt == TGT_INVALID) {
    printf("TGT_INVALID");
    return;
  }
  switch(TGT_READ_KIND(tgt)) {
    case TGT_VALUE_KIND_REG:
      printf("REG_%d[%d:%d]",
          TGT_READ_INDX(tgt),
          TGT_READ_FROM(tgt),
          TGT_READ_TO(tgt));
      break;
    case TGT_VALUE_KIND_CON:
      printf("CONST_%d[%d:%d]",
          TGT_READ_INDX(tgt),
          TGT_READ_FROM(tgt),
          TGT_READ_TO(tgt));
      break;

    case TGT_VALUE_KIND_STA:
      printf("STATE[%d:%d]",
          TGT_READ_FROM(tgt),
          TGT_READ_TO(tgt));
      break;

    case TGT_VALUE_KIND_INP:
      printf("INPUT[%d:%d]",
          TGT_READ_FROM(tgt),
          TGT_READ_TO(tgt));
      break;
  }
}
