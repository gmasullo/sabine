#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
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

int main(int ac, char ** av) {
  turing_machine_t machine;
  if(ac <= 1) {
    printf("Please provide a machine filename\n");
    exit(1);
  }

  test_target_values();

  tm_init_from_file(&machine,av[1]);
  tm_print_raw_tables(&machine);
}

