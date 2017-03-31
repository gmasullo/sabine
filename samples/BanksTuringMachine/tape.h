#ifndef TAPE_H
#define TAPE_H
#include <stdint.h>
#include "tape-device.h"

typedef struct tape_s tape_t;

tape_device_t * tape_new(int max_tape_size_bytes, int cell_size_bit);

#endif

