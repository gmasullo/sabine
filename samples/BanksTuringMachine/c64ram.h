#ifndef C64RAM_H
#define C64RAM_H
#include <stdint.h>
#include "tape-device.h"


tape_device_t * c64ram_new(int max_size, int head_size);

#endif

