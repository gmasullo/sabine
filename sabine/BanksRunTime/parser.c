#include <assert.h>


#ifdef SAB_TRACE
static void _print_state_stack(int * stack, int size) {
  int i;
  printf("STATES STACK [");
  for(i=0; i<size; i++) {
    printf(" %d:%d ",i,stack[i]);
  }
  printf("]\n");
}
#endif

static int parse_stream(sab_stream_t * stream, void * context) {
  static sab_stack_element_t sem_stack[3000];
  static int sta_stack[3000];
  int tk;
  sab_tokenizer_t * tokenizer;
  sab_stack_element_t lookahead;

  tokenizer = sab_tokenizer_new(stream);

  register int sab_n;

  int counter = 0;
  int stack_pointer = -1;

  lookahead.idx = -2;

  // PUSH INITIALI STATE
  sta_stack[++stack_pointer] = 0;

  while(1) {
    int state;
    if(counter++ >= 100000)
      break;

    state = sta_stack[stack_pointer];
    sab_n = sab_pact[state];

start:
#ifdef SAB_TRACE
    printf("Now in state: %d\n",state);
    _print_state_stack(sta_stack,stack_pointer+1);
#endif

    if(sab_n == sab_neg_inf) {
      goto def_reduce;
    }

read_lookahead:
    if(lookahead.idx == -2) {
      tk = tokenizer->next_token(tokenizer,&lookahead);
#ifdef SAB_TRACE
    if(lookahead.idx >= 0) 
      printf("lookahead is now %d '%s' at line %d and state is %d\n",
          lookahead.idx,
          sab_symbols[lookahead.idx].label,
          lookahead.end_loc.line,state);
    else
      printf("lookahead is invalid (read '%s')\n",
          lookahead.string);
#endif
    }

    sab_n += lookahead.idx;
    //if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != lookahead.idx) 
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != state)
      goto def_reduce;

    sab_n = sab_table[sab_n];


    if(sab_n < 0) {
      sab_n = -sab_n;
      goto reduce;
    }

shift:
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
    printf("Error: unexpected symbol at line %d (%s)\n",lookahead.end_loc.line,lookahead.string);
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
    assert(stack_pointer+1 >= sab_rules_rh_size[sab_n]);
    sab_stack_element_t ret;
    stack_pointer -= sab_rules_rh_size[sab_n];
    if(sab_reduce(&ret, context, sab_n, sab_rules_rh_size[sab_n], &(sem_stack[stack_pointer]))) {
      sem_stack[stack_pointer+1].sem_value = ret.sem_value;
    } 


    state = sta_stack[stack_pointer];
#ifdef SAB_TRACE
    printf("State is now %d\n",state);
#endif
    int symb = sab_rules_lh_symbol[sab_n];

    sab_n = sab_pact[state] + symb;
    //if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != symb) {
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != state) {
#ifdef SAB_TRACE
      printf("Symbol stack top is %d (%s)\n",symb,
        sab_symbols[symb].label);
#endif
      continue;
    }

    sab_n=sab_table[sab_n];
    sem_stack[++stack_pointer].idx = sab_rules_lh_symbol[sab_n];
    sta_stack[stack_pointer] = sab_n;

#ifdef SAB_TRACE
    printf("Symbol on top of stack '%s' %d, goto to state %d\n",
        sab_symbols[symb].label,symb,
        sab_n);
#endif
    sab_midrule(sab_n,sem_stack);
    continue;
accept:
    printf("Input accepted\n");
    break;
  }
  return 0;
}

int parse_file(const char * filename, void * context) {
  sab_stream_t  * file;
  file = (sab_stream_t*)sab_file_stream_new(filename);
  return parse_stream(file,context);
}
