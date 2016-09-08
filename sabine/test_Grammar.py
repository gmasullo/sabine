from Grammar import Grammar
from Grammar import PDA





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
    [ "group", [ "(", "expr", ")" ] ],
    [ "var", [ "X" ] ],
    [ "var", [ "Y" ] ],
    [ "var", [ "Z" ] ],
    ])

grammar = Grammar([
    [ "expr", [ "expr", "+", "expr" ] ],
    [ "expr", [ "expr", "-", "expr" ] ],
    [ "expr", [ "NUM" ] ],
    ])

assoc = [
  [ Grammar.ASSOC_LEFT, [ "+", "-" ] ]
]




grammar.assign_associativity(assoc)
grammar.describe()
pda = PDA(grammar)
pda.describe()

