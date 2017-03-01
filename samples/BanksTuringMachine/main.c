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

static void test_bitset() {
  bitset_t * bs = bs_new(8);

  //assert(bs_extract_bits(bs,0,7) == 0);

  assert(bs_get_bit(bs,1) == 0);
  bs_set_bit(bs,1);
  assert(bs_get_bit(bs,1) == 1);

  assert(bs_extract_bits(bs,0,7) == 2);

  bs_set_bit(bs,2);
  assert(bs_extract_bits(bs,0,7) == 6);

  bs_clear_bit(bs,2);
  assert(bs_extract_bits(bs,0,7) == 2);

  bs = bs_new(160);
  
  int i,pos;
  for(i=0;i<160;i++) {
    bs_set_bit(bs,i);
    assert(bs_get_bit(bs,i) == 1);
    bs_clear_bit(bs,i);
    assert(bs_get_bit(bs,i) == 0);
  }

  for(i=0,pos=0;i<160/8;i++,pos+=8) {
    bs_set_from_value(bs, i, pos, pos+7);
  }
}

int main(int ac, char ** av) {
  test_bitset();

  turing_machine_t machine;
  if(ac <= 1) {
    printf("Please provide a machine filename\n");
    exit(1);
  }


  tm_init_from_file(&machine,av[1]);
 // tm_dump_machine(&machine);
  int n_steps=0;
  //machine.trace_level = trace_normal;
  while(tm_execute_step(&machine) && n_steps < 1000) 
    n_steps++;
  printf("Executed #steps:  %d\n",machine.n_steps);
  printf("------\n");
  tape_dump_all(machine.tape);
}

