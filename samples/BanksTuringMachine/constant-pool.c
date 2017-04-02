#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include "constant-pool.h"

#define _NBIT_MASK(_nbits) \
        ((1 << (_nbits)) - 1)

void cp_init(constant_pool_t * self)  {
  // nothing to do here
  self->used_constants = 0;
}

int cp_add_constant(constant_pool_t * self, uint64_t value, int size) {
  int idx = self->used_constants ++;
  self->store[idx].value = value;
  self->store[idx].size = size;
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
