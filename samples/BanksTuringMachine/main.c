#include <stdio.h>
#include <stdlib.h>
#include "parser.h"
#include "turing-machine.h"

int main(int ac, char ** av) {
  turing_machine_t machine;
  if(ac <= 1) {
    printf("Please provide a machine filename\n");
    exit(1);
  }

  tm_init_from_file(&machine,av[1]);
#if 0
  tm_init(&machine);
  parse_file(av[1],&machine);
  tm_finalize(&machine);
#endif

}

