/*
    this is the traisiling code for ....
*/


int main() {
  sab_stream_t  * file;
  sab_tokenizer_t * tokenizer;
  sab_stack_element_t lookahead;
  printf("HELLO\n");

  file = (sab_stream_t*)sab_file_stream_new("/Users/gmasullo/dev/sabine/samples/GabrielSqlToy/sakila-db/sakila-tables.sql");
  tokenizer = sab_tokenizer_new(file);
  int tk;
  do {
    tk = tokenizer->next_token(tokenizer,&lookahead);
    printf("ENDED: from:(%d:%d), to:(%d:%d), accepting: %d, buf: '%s'\n",
        lookahead.start_loc.line,lookahead.start_loc.col,
        lookahead.end_loc.line,lookahead.end_loc.col,
        lookahead.idx,lookahead.string);
  }  while(tk != sab_eof);

}

