#ifndef TAPE_H
#define TAPE_H
#include <stdint.h>
#include "tape-device.h"

typedef struct tape_s tape_t;

#if 0

struct tape_s {
  int       max_tape_size;

  int       head_position;
  int       cell_bit_size; 
  
  int       left_alloced; // this is in bytes
  int       rite_alloced; // this is in bytes
  uint8_t * left_data;
  uint8_t * rite_data;

  int       max_read;
  int       min_read;

  int       max_written;
  int       min_written;

  /* */
  int       write_cursor;
};
#endif

tape_device_t * tape_new(int max_tape_size_bytes, int cell_size_bit);

#if 0
void     tape_destroy(tape_t *);

/* tape initialize */
void     tape_init_set_append_address(tape_t *, uint64_t address);
void     tape_init_append_byte(tape_t *, uint64_t address);


uint64_t tape_read(tape_t *);
void     tape_write(tape_t *,uint64_t value);
void     tape_write_at(tape_t *,int addr,uint64_t value);
uint64_t tape_read_at(tape_t *,int addr);

uint64_t tape_head_rite(tape_t *);
uint64_t tape_head_left(tape_t *);
uint64_t tape_get_position(tape_t *);
int      tape_set_position(tape_t *,uint64_t);
void     tape_dump_all(tape_t *);
#endif

#endif

