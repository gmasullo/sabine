#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <ctype.h>
#include <unistd.h>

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

#if 0
static void test_tape_n_bit(int n_bit, uint64_t mask) {
  tape_t * tape;
  int i;
  int size = 1000; //64*1024;

  printf("TESTI TAPE WITH HEAD SIZE: %d [%llx]\n",n_bit,mask);
  tape = tape_new(size,n_bit);
  for(i=0;i<size;i++) {
    tape_write(tape,i&mask);
    tape_head_rite(tape);
  }

  printf("\ndone\n");

  for(i=0;i<size;i++) {
    uint64_t value;
    tape_head_left(tape);
    value = tape_read(tape);
    if(value != ((size - i - 1) & mask)) {
      printf("Error: expect %llu, read %llu instead at pos %d\n",
          value,(size-i-1)&mask,size-i-1);
      assert(0);
    }
  }
}

static void test_tape() {
  int i;

  uint64_t masks[64];
  uint64_t mask = 1;
  for(i=0;i<64;i++) {
    masks[i] = mask;
    mask <<= 1;
    mask |= 1;
  }

  for(i=0; i<64; i++) 
    test_tape_n_bit(i+1,masks[i]);
}

static void __test_tape() {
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
#endif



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

static int dump_machine = 0;
static int trace_level = 0;
static int callback_disabled = 0;
static const char * file_name = 0;
static unsigned max_steps = 100000;
static unsigned execute = 1;

static void print_help(const char * pname) {
  printf("Syntax:\n"
      "%s <option> <turing-file>\n",pname);

  printf("\noptions are:\n");
  printf("\t-t\n\t\ttrace execution\n");
  printf("\t-d\n\t\tdump machine\n");
  printf("\t-s <N_STEPS>\n\t\tMAX NUMBER OF STEPS (default %d), -1 to run for ever\n",max_steps);
  printf("\t-n\n\t\tdon't execute the machine\n");
  printf("\t-b\n\t\tdisable all but 'on_step_not_defined' callbacks execution\n");
}

static int parse_arguments(int ac, char ** av) {
  int c;
  char * cvalue;
  while ((c = getopt (ac, av, "tdhs:nb")) != -1)
    switch (c)
    {
      case 'b':
        callback_disabled = 1;
        break;
      case 't':
        trace_level = trace_verbose;
        printf("TRACE LAVEL\n");
        break;
      case 'd':
        dump_machine = 1;
        break;
      case 'n':
        execute = 0;
        break;
      case 'h':
        print_help(av[0]);
        break;
      case 's':
        max_steps = atoi(optarg);
        printf("--->%d\n",max_steps);
        break;
      case '?':
        if (isprint (optopt))
          fprintf (stderr, "Unknown option `-%c'.\n", optopt);
        else
          fprintf (stderr,
              "Unknown option character `\\x%x'.\n",
              optopt);
        return 1;
      default:
        abort ();
    }
    int index;


    file_name = av[optind];
    for (index = optind+1; index < ac; index++)
          printf (" Ignored argument %s\n", av[index]);
  return 0;
}

int main(int ac, char ** av) {
  turing_machine_t machine;

  parse_arguments(ac,av);

  if(file_name == 0) {
    printf("Please provide a machine filename\n\n");
    print_help(av[0]);
    exit(1);
  }

  tm_init_from_file(&machine,file_name);
  if(dump_machine)
    tm_dump_machine(&machine);

  unsigned int n_steps=0;
  machine.trace_level = trace_level;
  if(callback_disabled) 
    machine.callbacks_enabled = 0;
  else
    machine.callbacks_enabled = 1;
  if(execute) 
    tm_run(&machine,max_steps);
  //tape_dump_all(machine.tape);
}

