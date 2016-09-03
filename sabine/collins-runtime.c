#include <stdio.h>
#include <string.h>
#include <stdlib.h>


void sbs_parse_string(const char * buffer, const char ** returned_value) {
  *returned_value = strdup(buffer);
}

void sbs_parse_float(const char * buffer, float * returned_value) {
  *returned_value = atof(buffer);
}

void sbs_parse_int(const char * buffer, long int * returned_value) {
  *returned_value = atoi(buffer);
}

