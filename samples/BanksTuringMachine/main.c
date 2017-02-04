#include <stdio.h>
#include <stdlib.h>
#include "parser.h"

int main(int ac, char ** av) {
  if(ac <= 1) {
    printf("Please provide a machine filename\n");
    exit(1);
  }
  parse_file(av[1],0);
}

