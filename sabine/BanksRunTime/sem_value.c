
char * sem_to_string_literal(const char * text) {
  printf("Converting to string literal, input: '%s'\n",text);
  return 0;
}
char * sem_to_string(const char * text) {
  printf("Converting to string, input: '%s'\n",text);
  return 0;
}
double sem_to_double(const char * text) {
  double v = atof(text);
  printf("Converted value: %3.5lf\n",v);
  return v;
}


