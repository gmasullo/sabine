#ifndef POOL_ALLOCATOR_H
#define POOL_ALLOCATOR_H
/* a pool_allocator allows to allocate (as of now, not deallocate) homogeneus objects
   from a pool of them, without calling malloc family function

   to use a pool_allocator, user need to declare it first with the macro:

   PA_TYPE(type_name) pool_obj;

   and then it must be init'ed:

   PA_INIT(pool_obj) 

   to allocate an object from the pool:

   new_object = PA_ALLOC(pool_object)

*/
#include <assert.h>

#ifndef PA_MAX_OBJECTS
  #define PA_MAX_OBJECTS 1024
#endif

#define PA_ALLOCATED(_pool_obj) (sizeof(((_pool_obj).pool))/sizeof((_pool_obj).pool[0]))

#define PA_TYPE(_type_name) struct pool_alloc_ ## _type_name ## _s {\
    _type_name pool[PA_MAX_OBJECTS];\
    int        used;\
}

#define PA_INIT(_pool_obj) do {\
  (_pool_obj).used = 0;\
} while(0)

#define PA_ALLOC(_pool_obj) ((_pool_obj).used < PA_ALLOCATED(_pool_obj) ? \
  & (_pool_obj).pool[ (_pool_obj).used ++ ] :\
  (assert(0),(void*)0))
  

#endif

