#include <stdlib.h>
#include <stdio.h>
#include <limits.h>
#include <assert.h>
#include "tape.h"

#define BITMASK(b) (1 << ((b) % CHAR_BIT))
#define BITSLOT(b) ((b) / CHAR_BIT)
#define BITOFFSET(b) ((b) % CHAR_BIT)
#define BITSET(a, b) ((a)[BITSLOT(b)] |= BITMASK(b))
#define BITCLEAR(a, b) ((a)[BITSLOT(b)] &= ~BITMASK(b))
#define BITTEST(a, b) ((a)[BITSLOT(b)] & BITMASK(b))
#define BITNSLOTS(nb) ((nb + CHAR_BIT - 1) / CHAR_BIT)

#define CHUNK_SIZE (64*1024)

#define SELF ((tape_t*)_s)

static void     tape_destroy(tape_device_t *);
static void     tape_init_set_append_address(tape_device_t *, uint64_t address);
static void     tape_init_append_byte(tape_device_t *, uint64_t address);
static uint64_t tape_read(tape_device_t *);
static void     tape_write(tape_device_t *,uint64_t value);
static void     tape_write_at(tape_device_t *,int addr,uint64_t value);
static uint64_t tape_read_at(tape_device_t *,int addr);
static int tape_head_rite(tape_device_t *);
static int tape_head_left(tape_device_t *);
static uint64_t tape_get_position(tape_device_t *);
static int      tape_set_position(tape_device_t *,uint64_t);

void     tape_dump_all(tape_t *);

struct tape_s {
  tape_device_t device;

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

tape_device_t * tape_new(int max_tape_size_bytes, int cell_size_bit) {
  tape_t * self;

  self = calloc(1,sizeof(tape_t));

  self->max_tape_size = max_tape_size_bytes;
  self->head_position = 0;
  self->cell_bit_size = cell_size_bit;

  self->left_alloced = CHUNK_SIZE;
  self->rite_alloced = CHUNK_SIZE;
  self->rite_data = calloc(1,CHUNK_SIZE);
  self->left_data = calloc(1,CHUNK_SIZE);


  self->device.move_head_rite = tape_head_rite;
  self->device.move_head_left = tape_head_left;

  self->device.set_head_pos = tape_set_position;
  self->device.get_head_pos = tape_get_position;
  self->device.read = tape_read;
  self->device.write = tape_write;
  self->device.set_append_address = tape_init_set_append_address;
  self->device.append_byte = tape_init_append_byte;

  self->device.read_at = tape_read_at; 
  self->device.write_at = tape_write_at; 


  return (tape_device_t*)self;
}

static void _resize_left(tape_t * self) {
  self->left_alloced += CHUNK_SIZE;
  self->left_data = realloc(self->left_data,self->left_alloced);
  assert(self->left_data);
}

static void _resize_rite(tape_t * self) {
  self->rite_alloced += CHUNK_SIZE;
  self->rite_data = realloc(self->rite_data,self->rite_alloced);
  assert(self->rite_data);
}

static void tape_destroy(tape_device_t * _s) {
  free(SELF->left_data);
  free(SELF->rite_data);
  free(SELF);
}

static void tape_write_at_pos(tape_t * self,int head_position, uint64_t value) {
  uint8_t * data;
  int       alloced;
  int  position;

  //printf("W %d:POS:%d - VAL:  %llu\n",self->cell_bit_size,head_position,value);

  if(head_position < 0)  {// if negative read on left side
    position = (1 - head_position) * self->cell_bit_size;
    data = self->left_data;
    alloced = self->left_alloced;
    if(BITSLOT(position+self->cell_bit_size) >= alloced) {
      _resize_left(self);
      alloced = self->left_alloced;
      data = self->left_data;
    }
  } else {
    position = head_position * self->cell_bit_size;
    data = self->rite_data;
    alloced = self->rite_alloced;
    if(BITSLOT(position+self->cell_bit_size) >= alloced) {
      _resize_rite(self);
      data = self->rite_data;
      alloced = self->rite_alloced;
    }
  }
  int i;
  unsigned offset;
#if 0
  printf("head position %d, bit aligned pos: %d, byte slot: %d, last bit: %d, alloc: %d\n",
      self->head_position,position,BITSLOT(position),
      BITSLOT(position+self->cell_bit_size),
      alloced);
#endif
  assert(BITSLOT(position)<alloced);
  assert(BITSLOT(position+self->cell_bit_size)<alloced);
  for(i=0,offset=position+self->cell_bit_size-1;i<self->cell_bit_size;i++,offset--) {
    if(value & 0x1)  {
      BITSET(data,offset);
    } else {
      BITCLEAR(data,offset);
    }
    value >>= 1;
  }
}

static void tape_write(tape_device_t * _s, uint64_t value) {
  if(SELF->head_position < SELF->min_written)
    SELF->min_written = SELF->head_position;

  if(SELF->head_position > SELF->max_written)
    SELF->max_written = SELF->head_position;

  tape_write_at_pos(SELF,SELF->head_position,value);
}

static void tape_write_at(tape_device_t *_s,int addr,uint64_t value) {
  if(addr< SELF->min_written)
    SELF->min_written = addr;

  if(addr> SELF->max_written)
    SELF->max_written = addr;

  tape_write_at_pos(SELF,addr,value);
}

uint64_t tape_read_at_pos(tape_t * self, int pos);

static uint64_t tape_read_at(tape_device_t *_s,int addr) {
  if(addr< SELF->min_read)
    SELF->min_written = addr;

  if(addr> SELF->max_read)
    SELF->max_written = addr;

  return tape_read_at_pos(SELF,addr);
}


uint64_t tape_read_at_pos(tape_t * self, int pos) {
  uint8_t * data;
  int       alloced;
  int  position;
  uint64_t  result;


  if(pos  < 0)  {// if negative read on left side
    position = 1 - pos;
    data = self->left_data;
    alloced = self->left_alloced;
    if(BITSLOT(position+self->cell_bit_size) >= alloced) {
      _resize_left(self);
      data = self->left_data;
      alloced = self->left_alloced;
    }
  } else {
    position = pos;
    data = self->rite_data;
    alloced = self->rite_alloced;
    if(BITSLOT(position+self->cell_bit_size) >= alloced) {
      _resize_rite(self);
      data = self->rite_data;
      alloced = self->rite_alloced;
    }
  }
  result = 0;
  position *= self->cell_bit_size;
  int i;
  unsigned offset;
  assert(BITSLOT(position)<alloced);
  assert(BITSLOT(position+self->cell_bit_size)<alloced);
  for(i=0,offset=position;i<self->cell_bit_size;i++,offset++) 
    result = (result<<1) | (BITTEST(data, offset)?1:0);

  return result;
}

static uint64_t tape_read(tape_device_t * _s) {
  if(SELF->head_position < SELF->min_read)
    SELF->min_read = SELF->head_position;

  if(SELF->head_position > SELF->max_read)
    SELF->max_read = SELF->head_position;

  uint64_t v = tape_read_at_pos(SELF,SELF->head_position);
  //printf("R %d:POS:%d - VAL:  %llu\n",self->cell_bit_size,self->head_position,v);
  return v;
}

static int tape_head_rite(tape_device_t * _s) {
  ++SELF->head_position;
  return 0;
}

static int tape_head_left(tape_device_t * _s) {
  --SELF->head_position;
  return 0;
}

static uint64_t tape_get_position(tape_device_t * _s) {
  return SELF->head_position;
}

static int tape_set_position(tape_device_t * _s, uint64_t pos) {
  if(pos < SELF->max_tape_size) {
   SELF->head_position = pos;
   return 0;
 } else 
   return -1;
}

void  tape_dump_all(tape_t *self) {
  int i;
  printf("TAPE: ");
  for(i=self->min_written;i<=self->max_written;i++) {
    uint64_t value = tape_read_at_pos(self,i);
    printf(" %d:%lld ",i,value);
  }
  printf("\n");
}

void tape_inc_writing_address(tape_t * self, uint64_t address) {
  self->write_cursor ++;
  printf("WA=====%d\n",self->write_cursor);
}

static void tape_init_set_append_address(tape_device_t * _s, uint64_t address) {
  SELF->write_cursor = address;
}

static void tape_init_append_byte(tape_device_t * _s, uint64_t value) {
  tape_write_at_pos(SELF,SELF->write_cursor,value);
  SELF->write_cursor++;
}


