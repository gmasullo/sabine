/*
    this is the trailing code for ....
*/
#include <assert.h>

static int parse(sab_tokenizer_t * tokenizer) {
  // parser state - TODO: put in a struct
  static sab_stack_element_t lookahead;
  static sab_stack_element_t sem_stack[3000];
  static int sta_stack[3000];
  int tk;

  register int sab_n;

  int counter = 0;
  int stack_pointer = 0;

  lookahead.idx = -2;

  while(1) {
    int state;
    if(counter++ >= 100000)
      break;
    state = sta_stack[stack_pointer];
    sab_n = sab_pact[state];

start:
#ifdef SAB_TRACE
    printf("Now in state: %d\n",state);
#endif

    if(sab_n == sab_neg_inf) {
      goto def_reduce;
    }

read_lookahead:
    if(lookahead.idx == -2) {
      do {
        tk = tokenizer->next_token(tokenizer,&lookahead);
      } while(sab_symbols[lookahead.idx].channel == chan_ignore);
    }

#ifdef SAB_TRACE
    printf("lookahead is %d '%s'\n",
        lookahead.idx,
        sab_symbols[lookahead.idx].label);
#endif

    sab_n += lookahead.idx;
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != lookahead.idx) 
      goto def_reduce;

    sab_n = sab_table[sab_n];

    if(sab_n < 0) {
      sab_n = -sab_n;
      goto reduce;
    }

#ifdef SAB_TRACE
    printf("Shift and goto to state %d\n",sab_n);
#endif
    sem_stack[++stack_pointer].idx = lookahead.idx;
    sta_stack[stack_pointer] = sab_n;
    lookahead.idx = -2;
    continue;

error:
    printf("Error: unexpected symbol\n");
    break;

def_reduce:
      sab_n = sab_def_reduces[state];
      if(sab_n == sab_neg_inf)
        goto error;
      if(sab_n == sab_neg_inf_accept)
        goto accept;
#ifdef SAB_TRACE
      printf("Default reduce in state %d, rule %d\n",state,sab_n);
#endif

reduce: // sab_n contains the rule to reduced
#ifdef SAB_TRACE
    printf("Reducing with rule: %d (symbol: %d '%s',  # to pull %d): '%s'\n",
        sab_n,
        sab_rules_lh_symbol[sab_n],
        sab_symbols[sab_rules_lh_symbol[sab_n]].label,
        sab_rules_rh_size[sab_n],
        sab_rules[sab_n].descr);
#endif

    assert(stack_pointer >= sab_rules_rh_size[sab_n]);


    stack_pointer -= sab_rules_rh_size[sab_n];
    sab_stack_element_t ret;
    printf("Reducing with %d elements\n", sab_rules_rh_size[sab_n]);
    sab_reduce(&ret, sab_n, sab_rules_rh_size[sab_n], &(sem_stack[stack_pointer]));

    // check for a goto
    state = sta_stack[stack_pointer];
#ifdef SAB_TRACE
    printf("State is now %d\n",state);
#endif
    int symb = sab_rules_lh_symbol[sab_n];

    sab_n = sab_pact[state] + symb;
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != symb) {
#ifdef SAB_TRACE
      printf("Symbol stack top is %d\n",symb);
#endif
      continue;
    }

    sab_n=sab_table[sab_n];
    sem_stack[++stack_pointer].idx = sab_rules_lh_symbol[sab_n];
    sta_stack[stack_pointer] = sab_n;
    continue;
accept:
    printf("Input accepted\n");
    break;
#if 0
endme:
    printf("State: %d, pact: %d, lookahead: %d (buf='%s', class='%s'), act: %d\n",
        state,sab_n,lookahead.idx,lookahead.string,sab_symbols[lookahead.idx].label,sab_n);
#endif
  }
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

