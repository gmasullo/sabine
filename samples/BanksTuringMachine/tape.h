#ifndef TAPE_H
#define TAPE_H
#include <stdint.h>

typedef struct tape_s tape_t;

#define CHUNK_SIZE 1024

struct tape_s {
  int       max_tape_size;

  int       head_position;
  int       cell_bit_size;
  
  int       left_alloced;
  int       rite_alloced;
  uint8_t * left_data;
  uint8_t * rite_data;

  int       max_read;
  int       min_read;

  int       max_written;
  int       min_written;
};

tape_t * tape_new(int max_tape_size_bytes, int cell_size_bit);
void     tape_destroy(tape_t *);

uint64_t tape_read(tape_t *);
void     tape_write(tape_t *,uint64_t value);
uint64_t tape_head_rite(tape_t *);
uint64_t tape_head_left(tape_t *);
uint64_t tape_get_position(tape_t *);
void     tape_dump_all(tape_t *);


#endif

