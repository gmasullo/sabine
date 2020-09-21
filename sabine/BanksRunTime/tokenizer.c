/*
   this is the tokenizer for BanksGenerator CBackEnd
*/


#include <ctype.h>

sab_tokenizer_t * sab_tokenizer_new(sab_stream_t * stream) {
  sab_tokenizer_t * self;

  self = calloc(1,sizeof(sab_tokenizer_t));

  self->stream = stream;
  self->next_token = sab_tokenizer_next_token;
  self->buf_len = 1024;
  self->buf = malloc(self->buf_len);
  self->tknzr_stack[0] = 0;
  self->tknzr_stack_ptr = 0;
  SAB_LOC_RESET(self->loc);

  return self;
}



#define TRACK_ME printf("HERE %s:%d\n",__FILE__,__LINE__)

int sab_tokenizer_next_token(sab_tokenizer_t * self, 
    SAB_CONTEXT_TYPE context,
    sab_stack_element_t * lookahead) {
  sab_stream_t * stream = self->stream;
  int * state_pntr;
  int state;
  int buf_len,buf_ptr;
  sab_loc_t start_loc; 
  struct sab_tknzr_tables * tables;
  int tknzr_idx;
  int skip_type;

#ifdef SAB_TRACE_TOKENIZER
    printf("Tokenizer - enter get_next_token\n");
#endif

reset_buffer:
  buf_ptr = 0;
  self->buf[buf_ptr] = 0;
#ifdef SAB_TRACE_TOKENIZER
    printf(" Tokenizer - reset buffer\n");
#endif
get_more_input:
  tknzr_idx = self->tknzr_stack[self->tknzr_stack_ptr];
  tables = &sab_tokenizers[tknzr_idx];
  state = 0;
#ifdef SAB_TRACE_TOKENIZER
    printf(" Tokenizer - reset state (tokenizer index is %d)\n",tknzr_idx);
#endif
  SAB_LOC_COPY(self->loc,start_loc);
  while(!stream->is_eof(stream)) {
    int ch;
    int input;
    int next_state;
    int accepting;
    state_pntr = tables->state_vectors[state];
    if(state_pntr[tables->n_inputs+2]) {// check if the state is allowing some transiction on input
      ch = stream->get_char(stream);   // if yes, get the next char
      if(ch == -1)
        goto return_eof;
    } else
      ch = -1;                         // if not, don't get the char at all
    if(ch != -1) {
      input = tables->input_translation[ch];
      //state_pntr = tables->state_vectors[state];
      next_state = input == -1 ? -1 : state_pntr[input];
      accepting = state_pntr[tables->n_inputs+1];
    } else {
      input = -1;
      next_state = -1;
      //state_pntr = tables->state_vectors[state];
      accepting = state_pntr[tables->n_inputs+1];
    }

#ifdef SAB_TRACE_TOKENIZER
    printf(" Tokenizer - state is %d (accepting? %s, next is %d,acceping %d), read ch: %d ('%c')\n",
        state,accepting?"yes":"no",next_state,accepting,ch,isprint(ch)?ch:'.');
#endif

    if(next_state == -1) {
      stream->unget_char(stream,ch);
      SAB_LOC_COPY(start_loc,lookahead->start_loc);
      SAB_LOC_COPY(self->loc,lookahead->end_loc);
      if(accepting != -1)
        lookahead->idx = accepting;
      else
        lookahead->idx = sab_invalid_char;
      lookahead->string = self->buf;
      lookahead->type = state_pntr[tables->n_inputs];
      goto handle_post_actions;
    }
    SAB_LOC_UPDATE(self->loc,ch);
    if(buf_ptr+2 >= self->buf_len) {
      self->buf_len *= self->buf_len;
      self->buf = realloc(self->buf,self->buf_len);
    }

    self->buf[buf_ptr++] = ch; self->buf[buf_ptr] = 0;

    state = next_state;
  }
return_eof:
  lookahead->idx = sab_eof;
  lookahead->string = "$eof";
  return sab_eof;

handle_post_actions:
  skip_type = do_token_action(self,context,tknzr_idx,lookahead);

  if(!skip_type) {
    switch(lookahead->type) {
      case token_type_more_input:
#ifdef SAB_TRACE_TOKENIZER
    printf("Tokenizer - status is %d, more input for token %d ('%s')\n",
        state,lookahead->idx,lookahead->string);
#endif
        goto get_more_input;
      case token_type_ignore:
#ifdef SAB_TRACE_TOKENIZER
    printf("Tokenizer - status is %d, ignoring token %d ('%s')\n",
        state,lookahead->idx,lookahead->string);
#endif
        goto reset_buffer;
      case token_type_no_type:
        break;
      default:
        // should do conversion
        sab_semanthic_switch(lookahead);
        break;
    }
  }
#ifdef SAB_TRACE_TOKENIZER
    printf("Tokenizer - status is %d, returning token %d ('%s')\n",
        state,lookahead->idx,lookahead->string);
#endif
  return lookahead->idx;
}


#if 0
const char * sab_get_token_string(int tok_id) {
  if(tok_id >= 0 && tok_id < sizeof(token_description)/sizeof(token_description[0])) {
    return token_description[tok_id].name;
  }
  return "<invalid_tok_id>";
}
#endif
