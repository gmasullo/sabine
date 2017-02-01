#include <assert.h>

static int parse_stream(sab_stream_t * stream, void * context) {
  static sab_stack_element_t sem_stack[3000];
  static int sta_stack[3000];
  int tk;
  sab_tokenizer_t * tokenizer;
  sab_stack_element_t lookahead;

  tokenizer = sab_tokenizer_new(stream);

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
      tk = tokenizer->next_token(tokenizer,&lookahead);
#ifdef SAB_TRACE
    if(lookahead.idx >= 0) 
      printf("lookahead is now %d '%s'\n",
          lookahead.idx,
          sab_symbols[lookahead.idx].label);
    else
      printf("lookahead is invalid (read '%s')\n",
          lookahead.string);
#endif
    }

    sab_n += lookahead.idx;
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != lookahead.idx) 
      goto def_reduce;

    sab_n = sab_table[sab_n];

    if(sab_n < 0) {
      sab_n = -sab_n;
      goto reduce;
    }

#ifdef SAB_TRACE
    printf("Shift '%s'and goto to state %d\n",
        sab_symbols[lookahead.idx].label,
        sab_n);
#endif
    ++stack_pointer;
    sem_stack[stack_pointer].idx = lookahead.idx;
    sem_stack[stack_pointer].sem_value = lookahead.sem_value;
    sta_stack[stack_pointer] = sab_n;
    sab_midrule(sab_n,sem_stack);
    lookahead.idx = -2;
    continue;

error:
    printf("Error: unexpected symbol at line %d\n",lookahead.end_loc.line);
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

    sab_stack_element_t ret;
    stack_pointer -= sab_rules_rh_size[sab_n];
    if(sab_reduce(&ret, sab_n, sab_rules_rh_size[sab_n], &(sem_stack[stack_pointer]))) {
      sem_stack[stack_pointer].sem_value = ret.sem_value;
    } 

    // check for a goto
    state = sta_stack[stack_pointer];
#ifdef SAB_TRACE
    printf("State is now %d\n",state);
#endif
    int symb = sab_rules_lh_symbol[sab_n];

    sab_n = sab_pact[state] + symb;
    sab_midrule(sab_n,sem_stack);
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != symb) {
#ifdef SAB_TRACE
      printf("Symbol stack top is %d\n",symb);
#endif
      continue;
    }

    sab_n=sab_table[sab_n];
    sem_stack[++stack_pointer].idx = sab_rules_lh_symbol[sab_n];
    sta_stack[stack_pointer] = sab_n;
    sab_midrule(sab_n,sem_stack);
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

int parse_file(const char * filename, void * context) {
  sab_stream_t  * file;
  file = (sab_stream_t*)sab_file_stream_new(filename);
  return parse_stream(file,context);
}
