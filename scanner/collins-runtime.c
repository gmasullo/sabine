#include <stdio.h>

const char * sbs_next_token(FILE * fin);

int main() {
  printf ("This is collins\n");
  while(!feof(stdin)) {
    const char * token;

    token = sbs_next_token(stdin);
    printf("TOKEN: '%s'\n",token);
  }
}
