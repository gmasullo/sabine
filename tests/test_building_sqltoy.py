from context import sabine
import pprint
from sabine import GabrielLoader 
from sabine.Grammar import Grammar
from sabine.Grammar import PDA
import subprocess,sys

def produce_grammar_and_pda(rule_set,trace=False):
  grammar = Grammar("emtpy_rules",rule_set)
  pda = PDA(grammar,trace_creation=trace)
  return grammar, pda

def test_grammar(grammar_string, input_text, expected,test_descr,verbose=False):
  pretty_printer = pprint.PrettyPrinter(depth=6, width=200)
  parser_data = GabrielLoader.get_parser_data_from_string(grammar_string)
  rules = parser_data["grammar"]

  if verbose:
    print "Rules:"
    for rule in rules:
      pretty_printer.pprint(rule)

  grammar, pda = produce_grammar_and_pda(rules)

  if verbose:
    pda.describe()

  result, descr = pda.run(input_text,trace_run=verbose)
  if result != expected:
    print "test: '%s' failed error: '%s'"%(test_descr,descr)
    return False
  else:
    print "test: '%s' succeded: '%s'"%(test_descr,descr)
    return True


def run_all_test_sets(test_sets,verbose=False):
  for test_set in test_sets:
    assert(len(test_set)==2)
    grammar = test_set[0]
    input_list = test_set[1]
    for input_text in input_list:
      descr = "rallo"
      inputs = input_text[0]
      expected = input_text[1]
      ret = test_grammar(grammar, inputs, expected,descr,verbose)
      if not ret:
        sys.exit(1)

grammar_1 = """
  create_table_stmt
   : K_A ( K_B | K_C ) ?
   ;

K_A := "A"
K_B := "B"
K_C := "C"
"""

grammar_2 = """
  create_table_stmt
   : ( K_A ( K_B  K_C )? )?
   ;

K_A := "A"
K_B := "B"
K_C := "C"
"""

grammar_3 = """
  parse 
    : (create_table_stmt)*
    ;
  create_table_stmt
   : ( K_A ( K_B  K_C )? )?
   ;

K_A := "A"
K_B := "B"
K_C := "C"
"""

test_sets = [
  [
    grammar_1,
    [
      [ [ "K_A" ], True ],
      [ [ "K_B" ], False ],
      [ [ "K_A", "K_B" ], True ],
      [ [ "K_A", "K_C" ], True ],
      [ [ "K_A", "K_C", "K_B" ], False ],
      [ [ "K_A", "K_B", "K_B" ], False ]
    ]
  ],
  [
    grammar_2,
    [
      [ [  ], True ],
      [ [ "K_A", ], True ],
      [ [ "K_A", "K_B", "K_C"  ], True ],
    ]
  ],
  [
    grammar_3,
    [
      [ [  ], True ],
      [ [ "K_A", ], True ],
      [ [ "K_A", "K_B", "K_C"  ], True ],
    ]
  ]
]

run_all_test_sets(test_sets)
sys.exit(0)


