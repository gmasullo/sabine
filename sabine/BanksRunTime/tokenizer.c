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
  self->lookahead_valid = 0;
  SAB_LOC_RESET(self->loc);

  return self;
}


#ifdef SAB_TRACE_TOKENIZER
#define sab_tok_log(fmt,...) do { printf("tokenizer | "); printf(fmt,##__VA_ARGS__); fflush(stdout); } while(0)
#else
#define sab_tok_log(fmt,...)
#endif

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

  sab_tok_log("enter get_next_token\n");

  if(!self->lookahead_valid) {
    self->lookahead = stream->get_char(stream);
    self->lookahead_valid = 1;
    if(self->lookahead == -1) 
      self->lookahead = -2;
  }

reset_buffer:
  buf_ptr = 0;
  self->buf[buf_ptr] = 0;
  sab_tok_log("reset buffer\n");
get_more_input:
  tknzr_idx = self->tknzr_stack[self->tknzr_stack_ptr];
  tables = &sab_tokenizers[tknzr_idx];
  state = 0;
  sab_tok_log("reset state (tokenizer index is %d)\n",tknzr_idx);
  SAB_LOC_COPY(self->loc,start_loc);
  while(1) {
    if(self->lookahead == -2 && state == 0) { // accept eof
      sab_tok_log("returing eof\n");
      lookahead->idx = sab_eof;
      lookahead->string = "$eof";
      return sab_eof;
    }


    state_pntr = tables->state_vectors[state];
    int input = self->lookahead >= 0 ? tables->input_translation[self->lookahead] : -1;

    sab_tok_log("state %d - lookahead is ascii %c (%d), internal %d\n",state,isprint(self->lookahead)?self->lookahead:'.',self->lookahead,input);

    if(input == -1 && state == 0) { // accept eof
      sab_tok_log("returing invalid char\n");
      lookahead->idx = sab_invalid_char;
      lookahead->string = "$invalid_char";
      return sab_invalid_char;
    }

    int next_state = input == -1 ? -1 : state_pntr[input];
    sab_tok_log("\\---->next state is %d\n",next_state);

    if(input == -1 || next_state == -1) { // 'ch' is an invalid char or eof!!!
      // verify if we are in a state where we can accept something
      int accepted_token = state_pntr[tables->n_inputs + 1];
      sab_tok_log("we can accpet token %d\n",accepted_token);
      lookahead->idx = accepted_token;
      lookahead->string = self->buf;
      lookahead->type = state_pntr[tables->n_inputs];
      goto tok_accept;
    }


    if(next_state == -1) {
      // we cannot accept this symbol
      assert(0);
    } else {
      // the char is good, lets consume it
      SAB_LOC_UPDATE(self->loc,self->lookahead);
      if(buf_ptr+2 >= self->buf_len) {
        self->buf_len *= self->buf_len;
        self->buf = realloc(self->buf,self->buf_len);
      }

      self->buf[buf_ptr++] = self->lookahead; self->buf[buf_ptr] = 0;
      self->lookahead = stream->get_char(stream);
      if(self->lookahead == -1) 
        self->lookahead = -2;
    }

    state = next_state;
  }
return_eof:
  lookahead->idx = sab_eof;
  lookahead->string = "$eof";
  return sab_eof;

tok_accept:
  SAB_LOC_COPY(start_loc,lookahead->start_loc);
  SAB_LOC_COPY(self->loc,lookahead->end_loc);
  lookahead->idx = state_pntr[tables->n_inputs+1];
  //lookahead->idx = sab_invalid_char;
  lookahead->string = self->buf;
  lookahead->type = state_pntr[tables->n_inputs];

  skip_type = do_token_action(self,context,tknzr_idx,lookahead);

  if(!skip_type) {
    switch(lookahead->type) {
      case token_type_more_input:
        goto get_more_input;
      case token_type_ignore:
        goto reset_buffer;
      case token_type_no_type:
        break;
      default:
        // should do conversion
        sab_semanthic_switch(lookahead);
        break;
    }
  }
    sab_tok_log("status is %d, returning token %d ('%s')\n",
        state,lookahead->idx,lookahead->string);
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
