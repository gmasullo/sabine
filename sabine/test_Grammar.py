from Grammar import Grammar
from Grammar import PDA
from GrammarDescribingVisitor import GrammarDescribingVisitor 
from GrammarBisonVisitor import GrammarBisonVisitor 
import subprocess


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


def test_grammar_against_bison(test_name,
    grammar,
    inputs,
    accept_expected,
    number_of_conflicts=0):

  print "Running bison test '%s'..."%test_name,

  bsource = "/tmp/prova.y"
  csource = "/tmp/prova.tab.c"
  boutput = "/tmp/prova.output"

  generator = GrammarBisonVisitor(bsource)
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
    subprocess.call(["rm" , bsource])
    subprocess.call(["rm" , boutput])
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
test_grammar_against_bison("test 4",grammar_4, [ "NUM", "+", "NUM" ], True)
test_grammar_against_bison("test 5",grammar_4, [ "NUM", "+", "NUM" ], True)
test_grammar_against_bison("test 6",grammar_0, [ "line" ], True)

