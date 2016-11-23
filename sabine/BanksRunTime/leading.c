#include <stdio.h>
#include <stdlib.h>

typedef struct sab_stream_s sab_stream_t;
typedef struct sab_stack_element_s sab_stack_element_t;

typedef struct sab_loc_s {
  int line,col;
} sab_loc_t;


struct sab_stack_element_s {
  sab_loc_t start_loc;
  sab_loc_t end_loc;
  int idx;
  char * string;
};

struct sab_stream_s {
  int (*get_char)(sab_stream_t *);
  void (*unget_char)(sab_stream_t *,int ch);
  int (*is_eof)(sab_stream_t *);
  int (*close)(sab_stream_t *);
  void (*rewind)(sab_stream_t *);
};

typedef struct {
  sab_stream_t super;

  FILE * f;
} sab_file_stream_t;

#define SAB_LOC_UPDATE(loc,ch) do {\
  if(ch == '\n') {\
    (loc).line++;\
    (loc).col = 1;\
  } else \
    (loc).col++;\
} while(0)

#define SAB_LOC_COPY(src,dst) do {\
  (dst).line = (src).line;\
  (dst).col = (src).col;\
} while(0)

#define SAB_LOC_RESET(loc) do {\
  (loc).line = 1;\
  (loc).col = 1;\
} while(0)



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

static sab_file_stream_t * sab_file_stream_new(const char * filename) {
  sab_file_stream_t * self = calloc(1,sizeof(sab_file_stream_t));

  self->super.get_char = sab_file_stream_get_char;
  self->super.is_eof = sab_file_stream_is_eof;
  self->super.close =  sab_file_stream_close;
  self->super.rewind = sab_file_stream_rewind;
  self->super.unget_char = sab_file_stream_unget_char;

  printf("OPENING '%s'\n",filename);
  self->f = fopen(filename,"r");

  return self;
}




