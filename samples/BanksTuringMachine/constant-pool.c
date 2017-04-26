#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include "constant-pool.h"

#ifdef GET_CONSTANT_AS_FUNCTION
struct const_s {
  int            size;
  uint64_t       value;
  UT_hash_handle hh;
};
#endif


#define _NBIT_MASK(_nbits) \
        ((1 << (_nbits)) - 1)

void cp_init(constant_pool_t * self)  {
  // nothing to do here
  self->used_constants = 0;
  self->hash = 0;
}

int cp_add_constant(constant_pool_t * self, uint64_t value, int size) {
  struct const_s * item;


  // try to see if we have the same key
  item = 0;
  HASH_FIND( hh, self->hash, &value, sizeof(value), item );

  if(item) {
   // printf("Value %lld already created at index %d\n",value,item->idx);
    return item->idx;
  }
  int idx = self->used_constants ++;
  assert(idx < MAX_SIZE);
  self->store[idx].value = value;
  self->store[idx].size = size;
  self->store[idx].idx = idx;

  //printf("Value %lld added at index %d\n",value,self->store[idx].idx);


  HASH_ADD( hh, self->hash, value, sizeof(value), &self->store[idx]);

  return idx;
}

#ifdef GET_CONSTANT_AS_FUNCTION
uint64_t cp_get_constant(constant_pool_t * self, int idx, int from, int to) {
  assert(from == 0);
  assert(idx >= 0 && idx < self->used_constants);
  return (self->store[idx].value&((1<<(to-from+1))-1));
}
#endif

int cp_get_constant_size(constant_pool_t * self, int idx) {
  assert(idx >= 0 && idx < self->used_constants);
  return (self->store[idx].size);
}

void cp_dump(constant_pool_t * self) {
  printf("Constant pool:\n");
  int i;
  for(i=0;i<self->used_constants;i++) {
    printf("- CONST_%d: value=0x%llx size=%d\n",
        i,
        self->store[i].value,
        self->store[i].size);
  }
}
