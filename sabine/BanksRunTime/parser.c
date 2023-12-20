#include <assert.h>

#ifdef SAB_TRACE 
static void _print_state_stack(int * stack, int size) {
  int i;
  printf("STATES STACK [");
  for(i=0; i<size; i++) {
//    printf(" %d:%d ",i,stack[i]);
    printf(" %d ",stack[i]);
  }
  printf("]\n");
}
#endif

#ifdef SAB_TRACE 
static void _print_sem_stack(
  sab_stack_element_t * sem_stack,
  int size) {
  int i;
  printf("SEM STACK [");
  for(i=1; i<size; i++) {
    printf(" %d:%d[%s] ",i,sem_stack[i].idx,
          sab_symbols[sem_stack[i].idx].label);
  }
  printf("]\n");
}
#endif

#ifndef SAB_CONTEXT_TYPE
#define SAB_CONTEXT_TYPE void *
#endif

static int parse_stream(sab_stream_t * stream, SAB_CONTEXT_TYPE context) {
  static sab_stack_element_t sem_stack[3000];
  static int sta_stack[3000];
  int tk;
  sab_tokenizer_t * tokenizer;
  sab_stack_element_t lookahead;
  int error = 0;

  tokenizer = sab_tokenizer_new(stream);

  register int sab_n;

  int counter = 0;
  int stack_pointer = -1;

  lookahead.idx = -2;

  // PUSH INITIALI STATE
  sta_stack[++stack_pointer] = 0;

  while(1) {
    int state;
start:
    if(counter++ >= 1000000)
      break;

    state = sta_stack[stack_pointer];
    sab_n = sab_pact[state];

//start:
#ifdef SAB_TRACE
    printf("Now in state: %d\n",state);
    _print_state_stack(sta_stack,stack_pointer+1);
    _print_sem_stack(sem_stack,stack_pointer+1);
#endif

    if(sab_n == sab_neg_inf) 
      goto def_reduce;

read_lookahead:
    if(lookahead.idx == -2) {
      tk = tokenizer->next_token(tokenizer,context,&lookahead);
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
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != state)
      goto def_reduce;

    sab_n = sab_table[sab_n];


    if(sab_n < 0) {
      sab_n = -sab_n;
      goto reduce;
    }



shift:
#ifdef SAB_TRACE
    printf("SHIFT '%s' AND GOTO TO STATE %d\n",
        sab_symbols[lookahead.idx].label,
        sab_n);
#endif
    ++stack_pointer;
    sem_stack[stack_pointer].idx = lookahead.idx;
    sem_stack[stack_pointer].sem_value = lookahead.sem_value;
    sem_stack[stack_pointer].start_loc = lookahead.start_loc;
    sem_stack[stack_pointer].end_loc = lookahead.end_loc;
    sta_stack[stack_pointer] = sab_n;
    sab_midrule(context,sab_n,sem_stack+stack_pointer,tokenizer);
    //tk = tokenizer->next_token(tokenizer,context,&lookahead);
    lookahead.idx = -2;

#if SAB_TRACE && 0
    _print_sem_stack(sem_stack,stack_pointer+1);
#endif
    continue;

error:
    {
      // unroll the stack to see if
      // the user added a recovery error
      while(stack_pointer >= 0) {
        state = sta_stack[stack_pointer--];
        int new_state = sab_pact[state] + sab_error;
        if(new_state >= 0 && new_state < sab_table_size && sab_check[new_state] == state) {
          new_state=sab_table[new_state];
          printf("Going on error to state:%d from state:%d\n",new_state,state);
          // shift the error
          stack_pointer += 2;
          sem_stack[stack_pointer].idx = sab_error;
          sta_stack[stack_pointer] = new_state;
          sab_midrule(context,state,sem_stack+stack_pointer,tokenizer);
          goto start; // cannot do "continue" here because we're already in a loop
        }
      }
    }

    if(lookahead.idx != -1) 
      printf("Error: unexpected symbol at line %d col %d (%s) - internal state: %d - lookahead %d (%s)\n",
          lookahead.end_loc.line,
          lookahead.end_loc.col,
          lookahead.string,state,lookahead.idx,sab_symbols[lookahead.idx].label);
    else
      printf("Error: unexpected unknown at line %d col %d (%s) - internal state: %d\n",
          lookahead.end_loc.line,
          lookahead.end_loc.col,
          lookahead.string,state);
    error = 2;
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
    //printf("\nSTATE: %d\n",state);
    //_print_state_stack(sta_stack,stack_pointer+1);
    //_print_sem_stack(sem_stack,stack_pointer+1);
    printf("REDUCING RULE \"%s\" (%d symb) - stack_pointer=%d\n",
        sab_rules[sab_n].descr,
        sab_rules_rh_size[sab_n],
        stack_pointer);
#endif

    assert(stack_pointer+1 >= sab_rules_rh_size[sab_n]);
    sab_stack_element_t ret;
    stack_pointer -= sab_rules_rh_size[sab_n];

    if(sab_reduce(&ret, context, sab_n, sab_rules_rh_size[sab_n], &(sem_stack[stack_pointer]),lookahead.idx,tokenizer)) {
      int n_elements = sab_rules_rh_size[sab_n];
      sem_stack[stack_pointer+1].sem_value = ret.sem_value;
      sem_stack[stack_pointer+1].start_loc = sem_stack[stack_pointer+2].start_loc;
      sem_stack[stack_pointer+1].end_loc = sem_stack[stack_pointer+n_elements].end_loc;
    } 

#if defined(SAB_TRACE) && 0
    _print_state_stack(sta_stack,stack_pointer+1);
    _print_sem_stack(sem_stack,stack_pointer+1);
    printf("\n");
#endif


    state = sta_stack[stack_pointer];
#ifdef SAB_TRACE
    printf("State is now %d\n",state);
#endif
    int symb = sab_rules_lh_symbol[sab_n];

    sab_n = sab_pact[state] + symb;
    if(sab_n < 0 || sab_n >= sab_table_size || sab_check[sab_n] != state) {
#ifdef SAB_TRACE
      printf("Symbol stack top is %d (%s)\n",symb,
        sab_symbols[symb].label);
#endif
      continue;
    }


    sem_stack[++stack_pointer].idx = symb;
    sab_n=sab_table[sab_n];
    sta_stack[stack_pointer] = sab_n;

    // after goto
#ifdef SAB_TRACE
    //_print_state_stack(sta_stack,stack_pointer+1);
    //_print_sem_stack(sem_stack,stack_pointer+1);
    //printf("\n");

    printf("Symbol on top of stack '%s' %d, GOTO to state %d\n",
        sab_symbols[symb].label,symb,
        sab_n);
#endif
    sab_midrule(context,sab_n,sem_stack+stack_pointer,tokenizer);
    continue;
accept:
    if(lookahead.idx == -2) {
      tk = tokenizer->next_token(tokenizer,context,&lookahead);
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


    if(lookahead.idx == sab_eof) {
      error = 0;
      //printf("Input accepted\n");
    } else {
      error = 1;
      //printf("Input accepted (not all input consumed, stil have '%s' at line %d)\n",lookahead.string,
      //    lookahead.end_loc.line);
    }
    break;
  }
  return error;
}

int parse_file(const char * filename, void * context) {
  sab_stream_t  * file;
  file = (sab_stream_t*)sab_file_stream_new(filename);
  return parse_stream(file,context);
}

int parse_string(const char * buffer, void * context) {
  sab_stream_t  * file;
  file = (sab_stream_t*)sab_string_stream_new(buffer);
  return parse_stream(file,context);
}

int parse_stdin(void * context) {
  sab_stream_t  * file;
  file = (sab_stream_t*)sab_stdin_stream_new();
  return parse_stream(file,context);
}
