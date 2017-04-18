#ifndef CONSTANT_POLL_H
#define CONSTANT_POLL_H
#include <stdint.h>
#include "uthash.h"

typedef struct constant_pool_s constant_pool_t;

enum {
  MAX_SIZE = 10*1024
};

#ifndef GET_CONSTANT_AS_FUNCTION
struct const_s {
  int            size;
  uint64_t       value;
  int            idx;
  UT_hash_handle hh;
};
#endif

struct constant_pool_s {
  int              used_constants;
  struct const_s    store[MAX_SIZE];
  struct const_s    * hash;
};

void     cp_init(constant_pool_t *);
int      cp_add_constant(constant_pool_t *, uint64_t value, int size);
int      cp_get_constant_size(constant_pool_t *, int idx);
void     cp_dump(constant_pool_t *);


#ifdef GET_CONSTANT_AS_FUNCTION
uint64_t cp_get_constant(constant_pool_t *, int idx, int from, int to);
#else
#define cp_get_constant(_slf,_idx,_fr,_to) \
    (assert(_fr==0),\
     (_slf)->store[_idx].value&((1<<(_to-_fr+1))-1))
#endif
#endif

