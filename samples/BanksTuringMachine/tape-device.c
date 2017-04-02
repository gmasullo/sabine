#include <stdio.h>
#include <string.h>
#include "tape.h"
#include "c64ram.h"


static struct tape_descr_s {
  const char * name;
  tape_device_t * (*new) (int max_tape_size_bytes, int cell_size_bit);
} tape_devices[] = {
  { "c64ram", c64ram_new },
  { "default", tape_new },
  { 0,0 }
};

tape_device_t * tape_factory(const char * tape_type, int max_size, int n_bits) {
  if(tape_type == 0) // if tape type is not specified return 'default' tape implementation
    return tape_new(max_size,n_bits);

  struct tape_descr_s * descr;

  for(descr = tape_devices; descr->name; descr++) {
    if(strcmp(tape_type,descr->name) == 0) 
      return descr->new(max_size,n_bits);
    printf("--->'%s'\n",descr->name);
  }

  return 0;
}
