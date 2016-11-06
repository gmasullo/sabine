from context import sabine

from sabine.Grammar import Grammar, PDA
from sabine.GrammarDescribingVisitor import GrammarDescribingVisitor 
from sabine.GrammarBisonVisitor import GrammarBisonVisitor 
import subprocess,sys


grammar_0 = Grammar("very_simple",[
    [ "input", [ "line" ] ],
    ])

grammar_1 = Grammar("grammar_1",[
    [ "expr", [ "expr", "+", "expr" ] ],
    [ "expr", [ "expr", "-", "expr" ] ],
    [ "expr", [ "NUM" ] ],
    ])


grammar_2 = Grammar("grammar_2",[
    [ "expr", [ "expr", "+", "addpart" ] ],
    [ "expr", [ "expr", "-", "addpart" ] ],
    [ "expr", [ "addpart" ] ],
    [ "addpart", [ "addpart", "*", "multpart" ] ],
    [ "addpart", [ "addpart", "/", "multpart" ] ],
    [ "addpart", [ "multpart" ] ],
    [ "multpart", [ "group", "^", "multpart" ] ],
    [ "multpart", [ "group" ] ],
    [ "group", [ "var" ] ],
    [ "group", [ "NUM" ] ],
    [ "group", [ "(", "expr", ")" ] ],
    [ "var", [ "X" ] ],
    [ "var", [ "Y" ] ],
    [ "var", [ "Z" ] ],
    ],
    [
      [ Grammar.ASSOC_LEFT, [ "+", "-" ] ]
    ]
)

grammar_3 = Grammar("grammar_3",[
    [ "input",  [ "line" ] ],
    [ "input",  [ "input", "line" ] ],
    [ "line",   [ "exp" ] ],
    [ "exp",    [ "NUM" ] ],
    [ "exp",    [ "exp", "+", "exp"] ],
    [ "exp",    [ "exp", "-", "exp"] ],
    [ "exp",    [ "exp", "*", "exp"] ],
    [ "exp",    [ "exp", "/", "exp"] ],
    [ "exp",    [ "-", "exp"] ],
    [ "exp",    [ "exp", "^", "exp"] ],
    [ "exp",    [ "(", "exp" , ")"] ]
    ])

grammar_4 = Grammar("sabine",[
          [ "input",                [ "element" ] ],
          [ "input",                [ "element" , "input" ] ],
          [ "element",              [ "token_def" ] ],
          [ "element",              [ "production_def" ] ],
          [ "token_def",            [ "tk_token", "ident" ] ],
          [ "production_def",       [ "ident", ":", "prod", "other_productions", ";" ] ],
          [ "production_def",       [ "ident", ":", "prod", ";" ]],
          [ "other_productions" ,   [ "|", "prod" ]],
          [ "other_productions" ,   [ "|", "prod", "other_productions"]],
          [ "prod" ,                [ "ident" ]],
          [ "prod" ,                [ "ident", "prod" ]]
         ])

grammar_5 = Grammar("grammar_5",
    [
          [ "production_def",       [ "ident", "prod_def_head", ";" ],                  "reduce_prod_def_1" ],
          [ "production_def",       [ "ident", "prod_def_head", "prod_def_tail", ";" ], "reduce_prod_def_2" ],
          [ "prod_def_head",        [ ':', "el_sequence" ],                             "reduce_prod_list"  ],
          [ "prod_def_tail",        [ '|', "el_sequence" ],                             "reduce_prod_list"  ],
          [ "prod_def_tail",        [ '|', "el_sequence", "prod_def_tail" ],            "reduce_prod_tail"  ],

          [ "el_sequence",          [ "ident" ],                                        "reduce_el_sequence_1"],
          [ "el_sequence",          [ "el_sequence", "ident" ],                         "reduce_el_sequence_2"]
         ])

grammar_6 = Grammar("sabine",[
  ['parse', ['auto_0']],
  ['create_table_stmt', ['auto_1']],
  ['auto_0', [], 'reduce_list_head'],
  ['auto_0', ['auto_0', 'auto_2'], 'reduce_list_tail'],
  ['auto_1', []],
  ['auto_1', ['auto_3']],
  ['auto_2', ['create_table_stmt']],
  ['auto_3', ['K_A', 'auto_4']],
  ['auto_4', []],
  ['auto_4', ['auto_5']],
  ['auto_5', ['K_B', 'K_C']]
])  

grammar_7 =  Grammar("sabine",[
  ['parse', ['auto_0']],
  ['sql_stmt_list', ['sql_stmt']],
  ['sql_stmt', ['auto_1', 'create_table_stmt']],
  ['create_table_stmt', ['K_CREATE', 'auto_2']],
  ['auto_0', [], 'reduce_list_head'],
  ['auto_0', ['auto_0', 'sql_stmt'], 'reduce_list_tail'],
  ['auto_1', []],
  ['auto_1', ['auto_3']],
  ['auto_2', []],
  ['auto_2', ['auto_4']],
  ['auto_3', ['K_EXPLAIN', 'auto_5']],
  ['auto_4', ['K_TEMP']],
  ['auto_4', ['K_TEMPORARY']],
  ['auto_5', []],
  ['auto_5', ['auto_6']],
  ['auto_6', ['K_QUERY', 'K_PLAN']]
])


def test_grammar_against_bison(test_name,
    grammar,
    inputs,
    accept_expected,
    number_of_conflicts=0,
    delete_outputs=True):

  print "Running bison test '%s'..."%test_name,

  for inp in inputs:
    if inp not in grammar.terminals:
      ret =  [ False, "Bad parameters passed: input '%s' is not a terminal"%inp ]
      print ret
      return ret


  bsource = "/tmp/prova.y"
  csource = "/tmp/prova.tab.c"
  eoutput = "/tmp/prova.exe"
  boutput = "/tmp/prova.output"

  precode = """
#define YYDEBUG 1
  // this is the precode
void yyerror (char const *s);
int yylex();

static int tokens[] = {
"""
  for i in inputs:
    if len(i) == 1:
      precode = precode + "'%s', " % i
    else:
      precode = precode + "%s, " % i

  precode = precode + "\n};\n"
  precode = precode + "static int tokens_count = sizeof(tokens)/sizeof(tokens[0]);\n"

  postcode = """
// this is the postcode
void
yyerror (char const *s)
{
//    fprintf (stderr, "%s\\n", s);
}
int yylex() {
  static int cnt = 0;
  if(cnt >= tokens_count)
    return 0;
  return tokens[cnt++];
}
int main()
{
  int ret;
  yydebug = 1;
  ret = yyparse();
  if(ret == 0) 
    fprintf(stderr,"Accepted\\n");
  else
    fprintf(stderr,"Rejected\\n");
  return ret;
}
"""

  generator = GrammarBisonVisitor(bsource,precode,postcode)
  grammar.visit(generator)

  subprocess.check_output(["bison", "-v", bsource, "-o", csource],stderr=subprocess.STDOUT)

  p1=subprocess.Popen(["grep", "^state", boutput, ], stdout=subprocess.PIPE)
  p2=subprocess.Popen([ "wc", "-l"], stdin=p1.stdout, stdout=subprocess.PIPE)
  p1.stdout.close()  # Allow p1 to receive a SIGPIPE if p2 exits.
  n_bison_state = int(p2.communicate()[0])

  try:
    p1=subprocess.check_output("grep conflicts %s"%boutput,shell=True )
  except subprocess.CalledProcessError as e:
    p1 = ""

  subprocess.check_output(["gcc", csource, "-o", eoutput],stderr=subprocess.STDOUT)

  if delete_outputs:
    subprocess.call(["rm" , csource])
  
  pda = PDA(grammar)

  # sabine is always creating a PDA one less
  # state on accept.
  if pda.get_n_states()+1 != n_bison_state:
    ret =  [ False, "bison created %d states, sabine created %d (have a look to '%s')"%(n_bison_state,pda.get_n_states(),boutput)]
  else:
    ret = [True, "success"]

  print ret
  if ret[0] != True:
    pda.describe()
    pass
  else:
    if delete_outputs:
      subprocess.call(["rm" , bsource])
      subprocess.call(["rm" , boutput])
      subprocess.call(["rm" , eoutput])

  if not delete_outputs:
      print "Please find the following output files:"
      print " --",bsource
      print " --",boutput
      print " --",csource
      print " --",eoutput
  return ret

def test_grammar(test_name,
    grammar,
    inputs,
    accept_expected,
    number_of_conflicts=0):
  print "Running test '%s'..."%test_name,
  pda = PDA(grammar)
  conflicts = pda.get_conflicts()
  if len(conflicts) != number_of_conflicts:
    ret = [ False, "different number of exepected conflicts (%d instead of %d)"%(len(conflicts),number_of_conflicts) ]
    print ret
    return ret 

  result =  pda.run(inputs) 
  if result[0] != accept_expected:
    print "Failed"
    if accept_expected:
      ret = [ False, "expected to accept, but rejected" ]
    else:
      ret = [ False, "expected to reject, but accepted" ]
  else:
    ret = [True,"success"]
  print ret
  return ret

test_grammar_against_bison("test 1",grammar_2, [ "NUM", "+", "X" ], True)
test_grammar_against_bison("test 2",grammar_2, [ "NUM", "+", "+", "X"], False)
test_grammar_against_bison("test 2",grammar_3, [ "NUM", "+", "NUM" ], True)
test_grammar_against_bison("test 4",grammar_4, [  ], True)
test_grammar_against_bison("test 5",grammar_4, [  ], True)
test_grammar_against_bison("test 6",grammar_0, [  ], True)
test_grammar_against_bison("test 5",grammar_5, [ "ident", ":", "ident", "|", "ident", "|", "ident",  ";" ], True, delete_outputs=True)
test_grammar_against_bison("test 6",grammar_6, [ "K_A", "K_B", "K_C"  ], True, delete_outputs=True)
test_grammar_against_bison("test 7",grammar_7, [ "K_CREATE" ], True, delete_outputs=False)
#test_grammar("test 7",grammar_7, [ "K_CREATE" ], True)

