#ifndef TAPE_DEVICE_H
#define TAPE_DEVICE_H

typedef struct tape_device_s tape_device_t;

#define TD_CALL(_obj,_method,...) \
  (_obj)->_method(_obj,## __VA_ARGS__)

struct tape_device_s {

  /* random read/write */
  uint64_t (*read_at)(tape_device_t *, int addr);
  void (*write_at)(tape_device_t *, int addr, uint64_t value);

  /* tape head */
  int (*set_head_pos)(tape_device_t *, uint64_t addr);
  uint64_t (*get_head_pos)(tape_device_t *);
  int (*move_head_rite)(tape_device_t *);
  int (*move_head_left)(tape_device_t *);
  uint64_t (*read)(tape_device_t *);
  void (*write)(tape_device_t *, uint64_t value);

  /* tape data init */
  void (*set_append_address)(tape_device_t *, uint64_t address);
  void (*append_byte)(tape_device_t *, uint64_t byte);

  /* destructor */
  void (*destroy)(tape_device_t*);
};

tape_device_t * tape_factory(const char * tape_type, int max_size, int n_bits);
#endif
