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
  for(i=to;i>=from;i--) {
    if(i<self->size) {
      value = (value<<1) | (BITTEST(self->data,i)?1:0);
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

static int get_number_of_bits(int n) {
  uint64_t pwr;
  int n_bits;
  n_bits = 0;
  for(pwr=1,n_bits=0;pwr<=n;pwr<<=1,n_bits++)  
    ;
  return n_bits;
}


bitset_t * bs_new_from_uint(unsigned int value) {
  unsigned int digits;

  digits = get_number_of_bits(value);

  if(digits == 0)
    digits = 1;

  bitset_t * self = bs_new(digits);

  digits = 0;
  while(value) {
    if(value & 0x1)
      BITSET(self->data, digits);
    digits++;
    value>>=1;
  }

  return self;
}

void bs_set_from_value_with_debug(bitset_t * self, uint64_t value, int from, int to) {
  int i;
  for(i=from;i<=to;i++) {
    int v = value & 1;
    if(value & 1) 
      BITSET(self->data,i);
    else
      BITCLEAR(self->data,i);
    value >>= 1;
  }
}

void  bs_set_from_value(bitset_t * self, uint64_t value, int from, int to) {
  int i;

  for(i=from;i<=to;i++) {
    if(value & 1) 
      BITSET(self->data,i);
    else
      BITCLEAR(self->data,i);
    value >>= 1;
  }
}

int bs_get_bit(bitset_t * self, int pos) {
  if(pos>=0 && pos<self->size) {
    return BITTEST(self->data, pos)?1:0;
  }
  return 0;
}

void bs_set_bit(bitset_t * self, int pos) {
  if(pos>=0 && pos<self->size) {
    BITSET(self->data,pos);
  }
}

void bs_clear_bit(bitset_t * self, int pos) {
  if(pos>=0 && pos<self->size) {
    BITCLEAR(self->data,pos);
  }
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

void bs_print_with_debug(bitset_t * self) {
  int i;
  for(i=self->size-1; i>=0; i--) {
    printf("[checking bit at %d is %d]\n",i,BITTEST(self->data,i));
    if(BITTEST(self->data, i)) 
      printf("1");
    else 
      printf("0");
  }
}

void bs_print(bitset_t * self) {
#if 0
  int i;
  for(i=self->size-1; i>=0; i--) {
    if(BITTEST(self->data, i)) 
      printf("1");
    else 
      printf("0");
  }
#endif

 uint64_t v =  bs_extract_bits(self, 0, self->size);
 printf("%llu",v);
}

void bs_print_hex(bitset_t * self) {
  int i;
  uint8_t value;
  uint8_t mask[] = { 0x1, 0x2, 0x4, 0x8 };

  value = 0;
  for(i=self->size-1;i>=0;i--) {
    value = value | BITTEST(self->data,i)?mask[i%3]:0;
    if(i%0xf==0) {
      printf("%1x",value);
      value = 0;
    }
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
