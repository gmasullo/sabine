#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
#include <limits.h>
#include "expr.h"
#define BITMASK(b) (1 << ((b) % CHAR_BIT))
#define BITSLOT(b) ((b) / CHAR_BIT)
#define BITSET(a, b) ((a)[BITSLOT(b)] |= BITMASK(b))
#define BITCLEAR(a, b) ((a)[BITSLOT(b)] &= ~BITMASK(b))
#define BITTEST(a, b) ((a)[BITSLOT(b)] & BITMASK(b))
#define BITNSLOTS(nb) ((nb + CHAR_BIT - 1) / CHAR_BIT)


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
