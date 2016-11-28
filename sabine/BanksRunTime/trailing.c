/*
    this is the trailing code for ....
*/


#if 0
static int parse(sab_tokenizer_t * tokenizer) {
  int tk;
  sab_stack_element_t lookahead;
  do {
    tk = tokenizer->next_token(tokenizer,&lookahead);

    if(sab_terminals[tk].channel != chan_ignore) {
      printf("ENDED: from:(%d:%d), to:(%d:%d), accepting: %d, buf: '%s'\n",
          lookahead.start_loc.line,lookahead.start_loc.col,
          lookahead.end_loc.line,lookahead.end_loc.col,
          lookahead.idx,lookahead.string);
    }
  }  while(tk != sab_eof);
  return 0;
}
#endif


static int parse(sab_tokenizer_t * tokenizer) {
  // parser state - TODO: put in a struct
  int state = 0;
  sab_stack_element_t lookahead;
  int tk;

  register int sab_n;


  sab_n = sab_pact[state];

  if(sab_n == sab_neg_inf) {
    printf("Default reduce\n");
    sab_n = sab_def_reduces[state];
    goto reduce;
  }


read_lookahead:
  do {
    tk = tokenizer->next_token(tokenizer,&lookahead);
  } while(sab_symbols[lookahead.idx].channel == chan_ignore);

  sab_n += lookahead.idx;
  if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != lookahead.idx) {
    // nothing to do but reduce
    sab_n = sab_def_reduces[state];
    goto reduce;
  }

reduce: // sab_n contains the rule to reduced
  printf("Reducing with rule: %d ('%s'\n",sab_n,sab_rules[sab_n].descr);
endme:
  printf("State: %d, pact: %d, lookahead: %d (buf='%s', class='%s'), act: %d\n",
      state,sab_n,lookahead.idx,lookahead.string,sab_symbols[lookahead.idx].label,sab_n);
  return 0;
}



int main() {
  sab_stream_t  * file;
  sab_tokenizer_t * tokenizer;
  printf("HELLO\n");

  file = (sab_stream_t*)sab_file_stream_new("/Users/gmasullo/dev/sabine/samples/GabrielSqlToy/sakila-db/sakila-tables.sql");
  tokenizer = sab_tokenizer_new(file);
  parse(tokenizer);

}

