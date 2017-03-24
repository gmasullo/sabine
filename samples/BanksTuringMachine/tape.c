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

tape_t * tape_new(int max_tape_size_bytes, int cell_size_bit) {
  tape_t * self;

  self = calloc(1,sizeof(tape_t));

  self->max_tape_size = max_tape_size_bytes;
  self->head_position = 0;
  self->cell_bit_size = cell_size_bit;

  self->left_alloced = CHUNK_SIZE;
  self->rite_alloced = CHUNK_SIZE;
  self->rite_data = calloc(1,CHUNK_SIZE);
  self->left_data = calloc(1,CHUNK_SIZE);
  return self;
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

void tape_destroy(tape_t * self) {
  free(self->left_data);
  free(self->rite_data);
  free(self);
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

void tape_write(tape_t * self, uint64_t value) {
  if(self->head_position < self->min_written)
    self->min_written = self->head_position;

  if(self->head_position > self->max_written)
    self->max_written = self->head_position;

  tape_write_at_pos(self,self->head_position,value);
}

void tape_write_at(tape_t *self,int addr,uint64_t value) {
  if(addr< self->min_written)
    self->min_written = addr;

  if(addr> self->max_written)
    self->max_written = addr;

  tape_write_at_pos(self,addr,value);
}

uint64_t tape_read_at_pos(tape_t * self, int pos);

uint64_t tape_read_at(tape_t *self,int addr) {
  if(addr< self->min_read)
    self->min_written = addr;

  if(addr> self->max_read)
    self->max_written = addr;

  return tape_read_at_pos(self,addr);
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
  if(pos >= 0xfffe) {
    printf("READING AT ADDRESS %04x value: %02llx\n",pos,result);
  }
  return result;
}

uint64_t tape_read(tape_t * self) {
  if(self->head_position < self->min_read)
    self->min_read = self->head_position;

  if(self->head_position > self->max_read)
    self->max_read = self->head_position;

  uint64_t v = tape_read_at_pos(self,self->head_position);
  //printf("R %d:POS:%d - VAL:  %llu\n",self->cell_bit_size,self->head_position,v);
  return v;
}

uint64_t tape_head_rite(tape_t * self) {
  return ++self->head_position;
}

uint64_t tape_head_left(tape_t * self) {
  return --self->head_position;
}

uint64_t tape_get_position(tape_t * self) {
  return self->head_position;
}

int tape_set_position(tape_t * self, uint64_t pos) {
  if(pos < self->max_tape_size) {
   self->head_position = pos;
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

void tape_init_set_append_address(tape_t * self, uint64_t address) {
  if(address == 0xfffe) {
    printf("ECCOMI\n");
  }
  self->write_cursor = address;
}

void tape_init_append_byte(tape_t * self, uint64_t value) {
  if(self->write_cursor >= 0xfffe) {
    printf("WRITING %02llx at %04x\n",value,self->write_cursor);
  }

  tape_write_at_pos(self,self->write_cursor,value);
  self->write_cursor++;
}


