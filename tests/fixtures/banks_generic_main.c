#include <stdio.h>
#include <sys/stat.h>
int parse_file(const char * filename, void *);
int main(int ac, char ** av) {
  if(ac < 2) {
    printf("No input provided\n");
    return 1;
  }

  const char * filename = av[1];
  struct stat file_stat;
  
  if(stat(filename, &file_stat) < 0) {
    printf("Cannot stat file '%s'\n",filename);
    return 2;
  }

  return parse_file(filename,0);
}

