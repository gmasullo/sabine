#include <stdio.h>
#include <stdlib.h>
#include <assert.h>

struct token_description {
  const char * name;
};


static int sab_file_stream_get_char(sab_stream_t * self) {
  int ch = fgetc(((sab_file_stream_t*)self)->f);
  return ch;
}

static void sab_file_stream_unget_char(sab_stream_t * self,int ch) {
  ungetc(ch,((sab_file_stream_t*)self)->f);
}

static int sab_file_stream_is_eof(sab_stream_t * self) {
  return feof(((sab_file_stream_t*)self)->f);
}

static int sab_file_stream_close(sab_stream_t * self) {
  return fclose(((sab_file_stream_t*)self)->f);
}

static void sab_file_stream_rewind(sab_stream_t * self) {
  rewind(((sab_file_stream_t*)self)->f);
}

sab_file_stream_t * sab_file_stream_new(const char * filename) {
  sab_file_stream_t * self = calloc(1,sizeof(sab_file_stream_t));

  self->super.get_char = sab_file_stream_get_char;
  self->super.is_eof = sab_file_stream_is_eof;
  self->super.close =  sab_file_stream_close;
  self->super.rewind = sab_file_stream_rewind;
  self->super.unget_char = sab_file_stream_unget_char;

  printf("OPENING '%s'\n",filename);
  self->f = fopen(filename,"r");

  assert(self->f);

  return self;
}

sab_file_stream_t * sab_stdin_stream_new() {
  sab_file_stream_t * self = calloc(1,sizeof(sab_file_stream_t));

  self->super.get_char = sab_file_stream_get_char;
  self->super.is_eof = sab_file_stream_is_eof;
  self->super.close =  sab_file_stream_close;
  self->super.rewind = sab_file_stream_rewind;
  self->super.unget_char = sab_file_stream_unget_char;

  printf("OPENING STADARD INPUT\n");
  self->f = stdin;

  return self;
}




