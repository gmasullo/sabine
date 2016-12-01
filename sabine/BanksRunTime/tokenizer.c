/*
   this is the tokenizer for BanksGenerator CBackEnd
*/

typedef struct sab_tokenizer_s sab_tokenizer_t;

int sab_tokenizer_next_token(sab_tokenizer_t * self, sab_stack_element_t * lookahead);

struct sab_tokenizer_s {
  int (*next_token)(sab_tokenizer_t * self, sab_stack_element_t * lookahead);

  int            status;
  sab_stream_t * stream;
  sab_loc_t      loc;
  char *         buf;
  int            buf_len;
};


sab_tokenizer_t * sab_tokenizer_new(sab_stream_t * stream) {
  sab_tokenizer_t * self;

  self = calloc(1,sizeof(sab_tokenizer_t));

  self->stream = stream;
  self->next_token = sab_tokenizer_next_token;
  self->buf_len = 1024;
  self->buf = malloc(self->buf_len);
  SAB_LOC_RESET(self->loc);

  return self;
}

int sab_tokenizer_next_token(sab_tokenizer_t * self, sab_stack_element_t * lookahead) {
  sab_stream_t * stream = self->stream;
  int * state_pntr;
  int state;
  int buf_len,buf_ptr;
  sab_loc_t start_loc; 

  state = 0;
  buf_ptr = 0;
  SAB_LOC_COPY(self->loc,start_loc);
  while(!stream->is_eof(stream)) {
    int ch;
    int input;
    int next_state;
    int accepting;
    ch = stream->get_char(stream);
    if(ch == -1) 
      continue;
    input = sab_input_tr[ch];
    state_pntr = sab_state_vector[state];
    next_state = state_pntr[input];
    accepting = state_pntr[sab_n_inputs];

    if(next_state == -1) {
      stream->unget_char(stream,ch);
      SAB_LOC_COPY(start_loc,lookahead->start_loc);
      SAB_LOC_COPY(self->loc,lookahead->end_loc);
      lookahead->idx = accepting;
      lookahead->string = self->buf;
      return accepting;
    }
    SAB_LOC_UPDATE(self->loc,ch);
    self->buf[buf_ptr++] = ch; self->buf[buf_ptr] = 0;

    //printf("input: %d, curr_state: %d, next_state: %d, accepting: %d, buf: '%s'\n",
    //    input,state,next_state,accepting,buf);

    state = next_state;
  }
  lookahead->idx = sab_eof;
  lookahead->string = "$eof";
  return sab_eof;
}



