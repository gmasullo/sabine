#include  <stdio.h>
#include <stdlib.h>
#include "c64ram.h"

#define SELF ((c64ram_t*)_s)


enum {
  MMF_READ   = 0x01,
  MMF_WRITE  = 0x02,

  MMF_RAM = MMF_READ | MMF_WRITE,
  MMF_ROM = MMF_READ,
};

typedef struct c64ram_s c64ram_t;

static uint8_t std_memmap[16] =
{
  /* 0x0000 */ MMF_RAM,
  /* 0x1000 */ MMF_RAM,
  /* 0x2000 */ MMF_RAM,
  /* 0x3000 */ MMF_RAM,
  /* 0x4000 */ MMF_RAM,
  /* 0x5000 */ MMF_RAM,
  /* 0x6000 */ MMF_RAM,
  /* 0x7000 */ MMF_RAM,
  /* 0x8000 */ MMF_RAM,
  /* 0x9000 */ MMF_RAM,

  /* 0xA000 */ MMF_ROM,
  /* 0xB000 */ MMF_ROM,

  /* 0xC000 */ MMF_RAM,
  /* 0xD000 */ MMF_ROM,
  /* 0xE000 */ MMF_ROM,
  /* 0xF000 */ MMF_ROM
};

#define SEG_FLAGS(_adr) (std_memmap[((_adr)>>12)])

#define CAN_READ(_adr) \
    (SEG_FLAGS(_adr) & MMF_READ)

#define CAN_WRITE(_adr) \
    (SEG_FLAGS(_adr) & MMF_WRITE)


struct c64ram_s {
  tape_device_t device;

  uint8_t * data;
  uint8_t * memmap;

  uint16_t head_addr;
  uint16_t append_addr;
};

static uint64_t read_at(tape_device_t * _s, int addr) {
  if(addr < 0)
    return 0;
  addr &= 0xffff;
  if(CAN_READ(addr)) 
    return SELF->data[addr];
  return 0;
}

static void write_at(tape_device_t * _s, int addr, uint64_t value) {
  if(addr < 0)
    return ;
  addr &= 0xffff;
  if(CAN_WRITE(addr)) 
    SELF->data[addr] = value & 0xff;
  return ;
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

static uint64_t _read(tape_device_t * _s) {
  return SELF->data[SELF->head_addr];
}

static void _write(tape_device_t * _s, uint64_t value) {
  SELF->data[SELF->head_addr] = value;
}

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
  self->memmap = std_memmap;

  return (tape_device_t*)self;

}

