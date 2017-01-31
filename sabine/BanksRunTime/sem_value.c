#include <assert.h>
#include <string.h>

char * sem_to_string_literal(const char * text) {
  int len = strlen(text);
  char * ret;
  assert(text[0]=='"'); assert(text[len-1]=='"');
  ret = malloc(len-1);
  memcpy(ret,text+1,len-2);
  return ret;
}
char * sem_to_string(const char * text) {
  return strdup(text);
}
double sem_to_double(const char * text) {
  return atof(text);
}

int sem_to_int(const char * text) {
  return atoi(text);
}


