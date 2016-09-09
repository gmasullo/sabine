from Grammar import Grammar
from Grammar import PDA

grammar = Grammar([
    [ "expr", [ "expr", "+", "expr" ] ],
    [ "expr", [ "expr", "-", "expr" ] ],
    [ "expr", [ "NUM" ] ],
    ])


#     <exp> ::= <exp> + <addpart> | <exp> - <addpart> | <addpart>
# <addpart> ::= <addpart> * <mulpart> | <addpart> / <mulpart> | <mulpart>
# <mulpart> ::= <group> ^ <mulpart> | <group>
#   <group> ::= <var> | ( <exp> )
#     <var> ::= X | Y | Z


grammar = Grammar([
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
    ])


assoc = [
  [ Grammar.ASSOC_LEFT, [ "+", "-" ] ]
]



def test_pda(pda,inputs):
  print "PDA"
  print pda.run(inputs)


grammar.assign_associativity(assoc)
pda = PDA(grammar)
test_pda(pda,[ "NUM", "+", "X" ])
test_pda(pda,[ "NUM", "+", "+", "X" ])

