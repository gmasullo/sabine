#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include "c64ram.h"

#define SELF ((c64ram_t*)_s)


enum {
  MMF_READ     = 0x01,
  MMF_WRITE    = 0x02,
  MMF_FURTHER  = 0x04,
  MMF_HANDLER  = 0x08,
  MMF_FAULT    = 0x10,

  MMF_RAM = MMF_READ | MMF_WRITE,
  MMF_ROM = MMF_READ,
};


typedef struct c64ram_s c64ram_t;
typedef struct bank_s   bank_t;
typedef struct bank_handler_s bank_handler_t;

struct bank_handler_s {
  uint8_t  (*read)(c64ram_t * , uint16_t );
  void     (*write)(c64ram_t * , uint16_t , uint8_t);
};

struct c64ram_s {
  tape_device_t device;

  uint8_t * data;

  uint16_t head_addr;
  uint16_t append_addr;
};

struct bank_s {
  uint8_t flags;
  union {
    bank_t *         further;
    bank_handler_t    handlers;
  } content;
};

static void vic2_write(c64ram_t * self, uint16_t addr, uint8_t value);
static uint8_t vic2_read(c64ram_t * self, uint16_t addr);

static bank_t vic2_memmap[16] = 
{
  /* 0x000 */ { .flags = MMF_HANDLER, .content =  { .handlers = { .write = vic2_write, .read = vic2_read } } },
  /* 0x100 */ { .flags = MMF_RAM },
  /* 0x200 */ { .flags = MMF_RAM },
  /* 0x300 */ { .flags = MMF_RAM },
  /* 0x400 */ { .flags = MMF_RAM },
  /* 0x500 */ { .flags = MMF_RAM },
  /* 0x600 */ { .flags = MMF_RAM },
  /* 0x700 */ { .flags = MMF_RAM },
  /* 0x800 */ { .flags = MMF_RAM },
  /* 0x900 */ { .flags = MMF_RAM },

  /* 0xA00 */ { .flags = MMF_ROM },
  /* 0xB00 */ { .flags = MMF_ROM },

  /* 0xC00 */ { .flags = MMF_RAM },
  /* 0xD00 */ { .flags = MMF_FAULT },
  /* 0xE00 */ { .flags = MMF_ROM },
  /* 0xF00 */ { .flags = MMF_ROM },
};


static bank_t base_memmap[16] =
{
  /* 0x0000 */ { .flags = MMF_RAM },
  /* 0x1000 */ { .flags = MMF_RAM },
  /* 0x2000 */ { .flags = MMF_RAM },
  /* 0x3000 */ { .flags = MMF_RAM },
  /* 0x4000 */ { .flags = MMF_RAM },
  /* 0x5000 */ { .flags = MMF_RAM },
  /* 0x6000 */ { .flags = MMF_RAM },
  /* 0x7000 */ { .flags = MMF_RAM },
  /* 0x8000 */ { .flags = MMF_RAM },
  /* 0x9000 */ { .flags = MMF_RAM },

  /* 0xA000 */ { .flags = MMF_ROM },
  /* 0xB000 */ { .flags = MMF_ROM },

  /* 0xC000 */ { .flags = MMF_RAM },
  /* 0xD000 */ { .flags = MMF_FURTHER, .content = { .further = vic2_memmap } },
  /* 0xE000 */ { .flags = MMF_ROM },
  /* 0xF000 */ { .flags = MMF_ROM },
};


#define CAN_READ(_flgs) \
    ((_flgs) & MMF_READ)

#define CAN_WRITE(_flgs) \
    ((_flgs) & MMF_WRITE)


#define IS_FURTHER_SPLIT(_flgs) ((_flgs) & MMF_FURTHER)

#define HAS_HANDLER(_flgs) ((_flgs) & MMF_HANDLER)

static void vic2_write(c64ram_t * self, uint16_t addr, uint8_t value) {
  printf("WRITING MEMORY OF VIC2, addr: 0x%04X\n",addr);
}
static uint8_t vic2_read(c64ram_t * self, uint16_t addr) {
  printf("READ MEMORY OF VIC2, addr: 0x%04X\n",addr);
  return 0;
}

static uint8_t _find_bank_and_read(c64ram_t * self,uint16_t addr) {
  uint8_t select;
  uint8_t flags;
  bank_t * bank;
  // level 0
  bank = base_memmap;

w_level_0:
  select = (addr>>12)&0xf;
  flags = bank[select].flags;
  if(IS_FURTHER_SPLIT(flags)) {
    bank = bank[select].content.further;
    goto w_level_1;
  }

  if(HAS_HANDLER(flags)) 
    return bank[select].content.handlers.read(self,addr);

  if(CAN_READ(flags)) {
    return self->data[addr];
  }

  return 0;

w_level_1:
  select = (addr>>8)&0xf;
  flags = bank[select].flags;
  if(IS_FURTHER_SPLIT(flags)) {
    bank = bank[select].content.further;
    goto w_level_2;
  }

  if(HAS_HANDLER(flags)) 
    return bank[select].content.handlers.read(self,addr);

  if(CAN_READ(flags)) 
    return self->data[addr];

  return 0;

w_level_2:
  select = (addr>>4)&0xf;
  flags = bank[select].flags;
  assert(!IS_FURTHER_SPLIT(flags));

  if(HAS_HANDLER(flags)) 
    return bank[select].content.handlers.read(self,addr);

  if(CAN_READ(flags)) 
    return self->data[addr];
  return 0;
}

static void _find_bank_and_write(c64ram_t * self,uint16_t addr,uint8_t value) {
  uint8_t select;
  uint8_t flags;
  bank_t * bank;
  // level 0
  bank = base_memmap;

w_level_0:
  select = (addr>>12)&0xf;
  flags = bank[select].flags;
  if(IS_FURTHER_SPLIT(flags)) {
    bank = bank[select].content.further;
    goto w_level_1;
  }

  if(HAS_HANDLER(flags)) {
    bank[select].content.handlers.write(self,addr,value);
    return;
  }

  if(CAN_WRITE(flags)) {
    printf("WRITING %02X at %04X\n",value,addr);
    self->data[addr] = value & 0xff;
  }

  return;

w_level_1:
  select = (addr>>8)&0xf;
  flags = bank[select].flags;
  if(IS_FURTHER_SPLIT(flags)) {
    bank = bank[select].content.further;
    goto w_level_2;
  }

  if(HAS_HANDLER(flags)) {
    bank[select].content.handlers.write(self,addr,value);
    return;
  }

  if(CAN_WRITE(flags)) {
    self->data[addr] = value & 0xff;
  }
  return;

w_level_2:
  select = (addr>>4)&0xf;
  flags = bank[select].flags;
  assert(!IS_FURTHER_SPLIT(flags));

  if(HAS_HANDLER(flags)) {
    bank[select].content.handlers.write(self,addr,value);
    return;
  }

  if(CAN_WRITE(flags)) 
    self->data[addr] = value & 0xff;
}


static uint64_t read_at(tape_device_t * _s, int addr) {
  if(addr < 0)
    return 0;
  addr &= 0xffff;
  return _find_bank_and_read(SELF,addr);
}

static void write_at(tape_device_t * _s, int addr, uint64_t value) {
  if(addr < 0)
    return ;
  addr &= 0xffff;
  _find_bank_and_write(SELF,addr,value);
}


static uint64_t _read(tape_device_t * _s) {
  return _find_bank_and_read(SELF,SELF->head_addr);
}

static void _write(tape_device_t * _s, uint64_t value) {
  _find_bank_and_write(SELF,SELF->head_addr,value);
}

static int set_head_pos(tape_device_t * _s, uint64_t addr) {
  SELF->head_addr = addr & 0xffff;
  return 0;
}

static uint64_t get_head_pos(tape_device_t * _s) {
  return SELF->head_addr;
}

static int move_head_rite(tape_device_t * _s) {
  SELF->head_addr++;
  SELF->head_addr &= 0xffff;
  return 0;
}

static int move_head_left(tape_device_t * _s) {
  SELF->head_addr--;
  SELF->head_addr &= 0xffff;
  return 0;
}


/* "append" functions are not following the 'banks' handler
   structure (i.e. they can write in ROM)*/
static void set_append_address(tape_device_t * _s, uint64_t address) {
  SELF->append_addr = address & 0xffff;
}

static void append_byte(tape_device_t * _s, uint64_t byte) {
  SELF->data[SELF->append_addr] = byte;
  SELF->append_addr ++;
  SELF->append_addr &= 0xffff;
}

tape_device_t * c64ram_new(int max_size, int head_size) {
  if(max_size != 0x10000) {
    fprintf(stderr,"Can only handle %d max size\n",0x10000);
    return 0;
  }
  if(head_size != 8) {
    fprintf(stderr,"Can only handle 8 head size\n");
    return 0;
  }

  c64ram_t * self;

  self = calloc(1,sizeof(*self));

  self->device.read_at = read_at;
  self->device.write_at = write_at;

  /* tape head */
  self->device.set_head_pos = set_head_pos;
  self->device.get_head_pos = get_head_pos;
  self->device.move_head_rite = move_head_rite;
  self->device.move_head_left = move_head_left;
  self->device.read = _read;
  self->device.write = _write;
  self->device.set_append_address = set_append_address;
  self->device.append_byte = append_byte;

  self->data = calloc(0x10000,1);

  return (tape_device_t*)self;
}

