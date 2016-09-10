from Grammar import Grammar
from Grammar import PDA
from GrammarDescribingVisitor import GrammarDescribingVisitor 
from GrammarBisonVisitor import GrammarBisonVisitor 



grammar_1 = Grammar([
    [ "expr", [ "expr", "+", "expr" ] ],
    [ "expr", [ "expr", "-", "expr" ] ],
    [ "expr", [ "NUM" ] ],
    ])


grammar_2 = Grammar([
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


grammar_3 = Grammar([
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



def test_grammar_against_bison(test_name,
    grammar,
    inputs,
    accept_expected,
    number_of_conflicts=0):
  generator =  GrammarBisonVisitor("prova.y")
  grammar.visit(generator)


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

test_grammar("test 1",grammar_2, [ "NUM", "+", "X" ], True)
test_grammar("test 2",grammar_2, [ "NUM", "+", "+", "X"], False)
test_grammar_against_bison("test 2",grammar_2, [ "NUM", "+", "NUM" ], True)

visitor = GrammarDescribingVisitor()
grammar_2.visit(visitor)
