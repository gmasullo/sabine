#include <stdio.h>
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


typedef struct sab_stream_s        sab_stream_t;
typedef struct sab_stack_element_s sab_stack_element_t;
typedef struct sab_tokenizer_s     sab_tokenizer_t;
typedef struct sab_tknze_descr_s   sab_tknzr_descr_t;


typedef struct sab_loc_s {
  int line,col;
} sab_loc_t;

struct sab_tknzr_tables {
  const char * name;
  int          n_inputs;
  int **       state_vectors;
  int *        input_translation;
};

struct sab_stack_element_s {
  sab_loc_t start_loc;
  sab_loc_t end_loc;
  int idx;
  int type;
  char * string;
  union sem_type sem_value;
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

typedef struct {
  sab_stream_t super;

  const char * buffer;
  int position;
  int eof;
} sab_string_stream_t;


#define MAX_DEPTH 10

struct sab_tokenizer_s {
  int (*next_token)(sab_tokenizer_t * self, SAB_CONTEXT_TYPE, sab_stack_element_t * lookahead);

  int            status;
  sab_stream_t * stream;
  sab_loc_t      loc;
  char *         buf;
  int            buf_len;
  int            tknzr_stack[MAX_DEPTH];
  int            tknzr_stack_ptr;

  int            lookahead;
  int            lookahead_valid;
};

int sab_tokenizer_next_token(sab_tokenizer_t * self, 
    SAB_CONTEXT_TYPE ,sab_stack_element_t * lookahead);

sab_file_stream_t * sab_file_stream_new(const char * filename);
sab_tokenizer_t *   sab_tokenizer_new(sab_stream_t * stream);
const char *        sab_get_token_string(int tok_id);
int                 parse_file(const char * filename, void *);
