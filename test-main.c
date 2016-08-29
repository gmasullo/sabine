#include <stdio.h>
#include "test.h"

int sbs_next_token(FILE * fin, sbs_token_t * token);

int main() {
  sbs_token_t token;
  printf ("This is collins\n");
  while(!feof(stdin)) {
    sbs_next_token(stdin,&token);
    printf("---->%d\n",token.type);
  }
}
