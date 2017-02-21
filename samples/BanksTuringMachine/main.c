#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include "tape.h"
#include "parser.h"
#include "turing-machine.h"

static void test_target_values() {
    int i;
    uint32_t value;
    uint32_t res;
    for(i=0; i<4; i++) {
      TGT_WRITE_KIND(value,i);
      res = TGT_READ_KIND(value);
      assert(res == i);
    }

    for(i=0; i<1024;i++) {
      TGT_WRITE_INDX(value,i);
      res = TGT_READ_INDX(value);
      assert(res == i);

      TGT_WRITE_TO(value,1023-i);
      res = TGT_READ_TO(value);
      assert(res == 1023-i);

      TGT_WRITE_FROM(value,i);
      res = TGT_READ_FROM(value);
      assert(res == i);
    }
}

static void test_tape() {
  tape_t * tape;
  uint64_t value;
 
  tape = tape_new(64 * 1024, 2);

  int i;
  for(i=0;i<1024;i++) {
    assert(tape_get_position(tape) == i);
    value = tape_read(tape);
    assert(value == 0);
    tape_write(tape,i);
    printf("At pos: %llu - value %llu\n",tape_get_position(tape),tape_read(tape));
    assert(tape_read(tape) == (i&3));
    tape_head_rite(tape);
    assert(tape_get_position(tape) == i+1);
  }
  //printf("At pos: %llu - value %llu\n",tape_get_position(tape),tape_read(tape));
  printf("---------------------\n");

  assert(tape_get_position(tape) == 1024);

  for(i=0;i<1024;i++) {
    tape_head_left(tape);
    value = tape_read(tape);
    printf("At pos: %llu - value %llu --- %d\n",tape_get_position(tape),tape_read(tape),i&3);
    assert(value == ((1023-i)&3));
    tape_write(tape,0);
    value = tape_read(tape);
    assert(value == 0);
  }

  tape_destroy(tape);
  exit(1);
}

int main(int ac, char ** av) {

  test_tape();

  turing_machine_t machine;
  if(ac <= 1) {
    printf("Please provide a machine filename\n");
    exit(1);
  }

  test_target_values();

  tm_init_from_file(&machine,av[1]);
  //tm_dump_machine(&machine);
}

