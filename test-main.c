#include <stdio.h>
#include <stdlib.h>
#include "test.h"

int sbs_next_token(FILE * fin, sbs_token_t * token);

int main() {
  sbs_token_t token;
  printf ("This is collins\n");
  while(!feof(stdin)) {
    sbs_next_token(stdin,&token);
    switch(token.type) {
      case tt_void:
        printf("void<%d>\n",token.token_id);
        break;
      case tt_string:
        printf("string: '%s'\n",token.v.v_string);
        break;
      case tt_float_const:
        printf("float constant: %f\n",token.v.v_float_const);
        break;
      case tt_int_const:
        printf("int constant: %ld\n",token.v.v_int_const);
        break;
      default:
        printf("ERROR\n");
        break;
    }
  }
}
