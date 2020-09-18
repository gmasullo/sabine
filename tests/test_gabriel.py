from context import sabine
import pprint
from sabine import GabrielLoader 
from sabine.Grammar import Grammar
from sabine.Grammar import PDA
import subprocess,sys,unittest

def produce_grammar_and_pda(rule_set,trace=False):
  grammar = Grammar("emtpy_rules",rule_set)
  pda = PDA(grammar,trace_creation=trace)
  return grammar, pda

def test_grammar(grammar_string, input_text, expected,test_descr,verbose=False):
  pretty_printer = pprint.PrettyPrinter(depth=6, width=200)
  parser_data = GabrielLoader.get_parser_data_from_string(grammar_string)
  rules = parser_data["grammar"]

  if verbose:
    print ("Rules:")
    for rule in rules:
      pretty_printer.pprint(rule)

  grammar, pda = produce_grammar_and_pda(rules)

  if verbose:
    pda.describe()

  result, descr = pda.run(input_text,trace_run=verbose)
  if result != expected:
    print ("test: '%s' failed error: '%s'"%(test_descr,descr))
    return False
  else:
    print ("test: '%s' succeded: '%s'"%(test_descr,descr))
    return True


def run_all_test_sets(test_sets,verbose=False):
  
  for group_n in range(len(test_sets)):
    test_set = test_sets[group_n]
    base_descr = "group_%d"%(group_n+1)
    assert(len(test_set)==2)
    grammar = test_set[0]
    input_list = test_set[1]
    for input_n in range(len(input_list)):
      input_text = input_list[input_n]
      descr = "%s_%d"%(base_descr,input_n+1)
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
grammar_4 = """
parse
 : sql_stmt*
 ;

sql_stmt_list
 : sql_stmt 
 ;

sql_stmt
 : (K_EXPLAIN (K_QUERY K_PLAN)?) ? create_table_stmt
 ;

create_table_stmt
   : K_CREATE ( K_TEMP | K_TEMPORARY ) ?
   ;


K_EXPLAIN := #"explain"
K_QUERY := #"query"
K_PLAN := #"plan"
K_CREATE := #"create"
K_TEMP := #"temp"
K_TEMPORARY := #"temporary"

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
  ],
  [
    grammar_4,
      [
        [ [ ], True ],
        [ [ "K_CREATE" ], True ],
        [ [ "K_CREATE","K_TEMP" ], True ],
        [ [ "K_CREATE","K_TEMPORARY" ], True ],
        [ [ "K_EXPLAIN", "K_CREATE" ], True ],
        [ [ "K_EXPLAIN", "K_CREATE","K_TEMP" ], True ],
        [ [ "K_EXPLAIN", "K_CREATE","K_TEMPORARY" ], True ],
        [ [ "K_EXPLAIN", "K_QUERY", "K_PLAN", "K_CREATE" ], True ],
        [ [ "K_EXPLAIN", "K_QUERY", "K_PLAN", "K_CREATE","K_TEMP" ], True ],
        [ [ "K_EXPLAIN", "K_QUERY", "K_PLAN", "K_CREATE","K_TEMPORARY" ], True ],
      ]
   ]
]

#run_all_test_sets(test_sets,False)
#sys.exit(0)

class GabrielTest(unittest.TestCase):
    pass

def test_generator(grammar_string, input_text, expected):
    def func(self):
      pretty_printer = pprint.PrettyPrinter(depth=6, width=200)
      parser_data = GabrielLoader.get_parser_data_from_string(grammar_string)
      rules = parser_data["grammar"]
      grammar, pda = produce_grammar_and_pda(rules)
      result, descr = pda.run(input_text,trace_run=False)
      self.assertEqual(result, expected)
    return func

if __name__ == '__main__':
  for group_n in range(len(test_sets)):
    test_set = test_sets[group_n]
    base_descr = "group_%d"%(group_n+1)
    assert(len(test_set)==2)
    grammar = test_set[0]
    input_list = test_set[1]
    for input_n in range(len(input_list)):
      input_text = input_list[input_n]
      test_name = "test_%s_%d"%(base_descr,input_n+1)
      inputs = input_text[0]
      expected = input_text[1]
      test_func = test_generator(grammar, inputs, expected)
      setattr(GabrielTest, test_name, test_func)
  unittest.main()



