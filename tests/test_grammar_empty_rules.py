import sys
from context import sabine
from sabine.Grammar import Grammar, PDA
from sabine.GrammarDescribingVisitor import GrammarDescribingVisitor 
from sabine.GrammarBisonVisitor import GrammarBisonVisitor 

rule_set_1 = [
  [ "input", ["a", "B", "c"] ],
  [ "B", [ "b" ]] ,
  [ "B", [ ]]
]

rule_set_2 = [
  [ "input", ["a", "B", "C", "d"] ],
  [ "B", [ "b" ]] ,
  [ "B", [ ]],
  [ "C", [ "c" ]] ,
  [ "C", [ ]]
]

rule_set_3 = [
  [ "input", ["a", "B", "C"] ],
  [ "B", [ "b" ]] ,
  [ "B", [ ]],
  [ "C", [ "c" ]] ,
  [ "C", [ ]]
]

rule_set_4 = [
  [ "input", ["A", "b", "c"] ],
  [ "A", [ "a" ]] ,
  [ "A", [ ]],
]

rule_set_5 = [
  [ "input", [ "input", "a" ]],
  [ "input", [ ]],
]

rule_set_6 = [
  [ "input", [ "input", "input_el" ]],
  [ "input", [ "input_el" ]],
  [ "input_el", [ "inp_a" ]],
  [ "input_el", [ "inp_b" ]],
  [ "input_el", [ "inp_c" ]],
  [ "inp_a",    [ "a", "i" ]],
  [ "inp_b",    [ "b", "i" ]],
  [ "inp_c",    [ "c", "i" ]],
]


test_sets = [
  [
    "single nullabe symbol in the middle of the rule", # description of the set
    rule_set_1,                                        # production rules to use for this set
    [          
      [ True, ["a", "b", "c" ]],
      [ True, ["a", "c" ]],
      [ False, ["a", "b", "b", "c" ]],
      [ False, ["a", "c", "b", "c" ]],
    ], 
  ],
  [
    "two nullabe symbols in the middle of the rule", # description of the set
    rule_set_2,                                        # production rules to use for this set
    [         
      [True, ["a", "b", "c", "d" ]],
      [True, ["a", "d" ]],
      [True, ["a", "c", "d" ]],
      [True, ["a", "b", "d" ]],
    ] 
  ],
  [
    "two nullabe symbols at the end of the rule", # description of the set
    rule_set_3,                                        # production rules to use for this set
    [         
      [True, ["a", "b", "c" ]],
      [True, ["a" ]],
      [True, ["a", "c" ]],
      [True, ["a", "b"]],
      #[False, ["a", "c", "b" ]],
    ] 
  ],
  [
    "single nullabe symbol at the begin of the rule", # description of the set
    rule_set_4,                                        # production rules to use for this set
    [         
      [True, ["a", "b", "c" ]],
      [True, ["b", "c" ]],
      [False, ["a", "a", "b", "c" ]],
    ] 
  ],
  [
    "empty input + list of same symbol", # description of the set
    rule_set_5,                                        # production rules to use for this set
    [         
      [True,  [ ]],
      [True,  [ "a" ]],
      [True,  [ "a", "a" ]],
      [True,  [ "a", "a", "a", "a", "a", "a", "a", "a", "a", "a", "a", "a" ]],
    ] 
  ],
  [
    "input is a list of elements", # description of the set
    rule_set_6,                                        # production rules to use for this set
    [         
      [True,  [ "a", "i"]],
      [True,  [ "a", "i", "a", "i" ]],
      [True,  [ "a", "i", "b", "i" ]],
      [True,  [ "a", "i", "c", "i" ]],
      [False,  [ "i", "a" ]],
    ] 
  ]
]

def produce_grammar_and_pda(rule_set,trace=False):
  grammar = Grammar("emtpy_rules",rule_set)
  pda = PDA(grammar,trace_creation=trace)
  return grammar, pda

def assert_grammar_is_working(rule_set,expected,symbols):
  grammar, pda = produce_grammar_and_pda(rule_set)
  result, descr = pda.run(symbols,trace_run=False)
  assert expected == result
  return None


def help_func_generate():
  for t in test_sets:
      set_name = t[0].replace(" ","_")
      rule_set = t[1]
      inputs = t[2]
      n = 0
      for inp in inputs:
        test_name = "test_%s_%d"%(set_name,n)
        expected = inp[0]
        symbols = inp[1]
        print ("def %s():"%test_name)
        print ("  rule_set = %s"%rule_set)
        print ("  symbols = %s"%symbols)
        print ("  assert_grammar_is_working(rule_set,%s,symbols)"%(expected))
        n = n + 1


#help_func_generate()
def test_single_nullabe_symbol_in_the_middle_of_the_rule_0():
  rule_set = [['input', ['a', 'B', 'c']], ['B', ['b']], ['B', []]]
  symbols = ['a', 'b', 'c']
  assert_grammar_is_working(rule_set,True,symbols)
def test_single_nullabe_symbol_in_the_middle_of_the_rule_1():
  rule_set = [['input', ['a', 'B', 'c']], ['B', ['b']], ['B', []]]
  symbols = ['a', 'c']
  assert_grammar_is_working(rule_set,True,symbols)
def test_single_nullabe_symbol_in_the_middle_of_the_rule_2():
  rule_set = [['input', ['a', 'B', 'c']], ['B', ['b']], ['B', []]]
  symbols = ['a', 'b', 'b', 'c']
  assert_grammar_is_working(rule_set,False,symbols)
def test_single_nullabe_symbol_in_the_middle_of_the_rule_3():
  rule_set = [['input', ['a', 'B', 'c']], ['B', ['b']], ['B', []]]
  symbols = ['a', 'c', 'b', 'c']
  assert_grammar_is_working(rule_set,False,symbols)
def test_two_nullabe_symbols_in_the_middle_of_the_rule_0():
  rule_set = [['input', ['a', 'B', 'C', 'd']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a', 'b', 'c', 'd']
  assert_grammar_is_working(rule_set,True,symbols)
def test_two_nullabe_symbols_in_the_middle_of_the_rule_1():
  rule_set = [['input', ['a', 'B', 'C', 'd']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a', 'd']
  assert_grammar_is_working(rule_set,True,symbols)
def test_two_nullabe_symbols_in_the_middle_of_the_rule_2():
  rule_set = [['input', ['a', 'B', 'C', 'd']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a', 'c', 'd']
  assert_grammar_is_working(rule_set,True,symbols)
def test_two_nullabe_symbols_in_the_middle_of_the_rule_3():
  rule_set = [['input', ['a', 'B', 'C', 'd']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a', 'b', 'd']
  assert_grammar_is_working(rule_set,True,symbols)
def test_two_nullabe_symbols_at_the_end_of_the_rule_0():
  rule_set = [['input', ['a', 'B', 'C']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a', 'b', 'c']
  assert_grammar_is_working(rule_set,True,symbols)
def test_two_nullabe_symbols_at_the_end_of_the_rule_1():
  rule_set = [['input', ['a', 'B', 'C']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a']
  assert_grammar_is_working(rule_set,True,symbols)
def test_two_nullabe_symbols_at_the_end_of_the_rule_2():
  rule_set = [['input', ['a', 'B', 'C']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a', 'c']
  assert_grammar_is_working(rule_set,True,symbols)
def test_two_nullabe_symbols_at_the_end_of_the_rule_3():
  rule_set = [['input', ['a', 'B', 'C']], ['B', ['b']], ['B', []], ['C', ['c']], ['C', []]]
  symbols = ['a', 'b']
  assert_grammar_is_working(rule_set,True,symbols)
def test_single_nullabe_symbol_at_the_begin_of_the_rule_0():
  rule_set = [['input', ['A', 'b', 'c']], ['A', ['a']], ['A', []]]
  symbols = ['a', 'b', 'c']
  assert_grammar_is_working(rule_set,True,symbols)
def test_single_nullabe_symbol_at_the_begin_of_the_rule_1():
  rule_set = [['input', ['A', 'b', 'c']], ['A', ['a']], ['A', []]]
  symbols = ['b', 'c']
  assert_grammar_is_working(rule_set,True,symbols)
def test_single_nullabe_symbol_at_the_begin_of_the_rule_2():
  rule_set = [['input', ['A', 'b', 'c']], ['A', ['a']], ['A', []]]
  symbols = ['a', 'a', 'b', 'c']
  assert_grammar_is_working(rule_set,False,symbols)
def test_empty_input_plus_list_of_same_symbol_0():
  rule_set = [['input', ['input', 'a']], ['input', []]]
  symbols = []
  assert_grammar_is_working(rule_set,True,symbols)
def test_empty_input_plus_list_of_same_symbol_1():
  rule_set = [['input', ['input', 'a']], ['input', []]]
  symbols = ['a']
  assert_grammar_is_working(rule_set,True,symbols)
def test_empty_input_plus_list_of_same_symbol_2():
  rule_set = [['input', ['input', 'a']], ['input', []]]
  symbols = ['a', 'a']
  assert_grammar_is_working(rule_set,True,symbols)
def test_empty_input_plus_list_of_same_symbol_3():
  rule_set = [['input', ['input', 'a']], ['input', []]]
  symbols = ['a', 'a', 'a', 'a', 'a', 'a', 'a', 'a', 'a', 'a', 'a', 'a']
  assert_grammar_is_working(rule_set,True,symbols)
def test_input_is_a_list_of_elements_0():
  rule_set = [['input', ['input', 'input_el']], ['input', ['input_el']], ['input_el', ['inp_a']], ['input_el', ['inp_b']], ['input_el', ['inp_c']], ['inp_a', ['a', 'i']], ['inp_b', ['b', 'i']], ['inp_c', ['c', 'i']]]
  symbols = ['a', 'i']
  assert_grammar_is_working(rule_set,True,symbols)
def test_input_is_a_list_of_elements_1():
  rule_set = [['input', ['input', 'input_el']], ['input', ['input_el']], ['input_el', ['inp_a']], ['input_el', ['inp_b']], ['input_el', ['inp_c']], ['inp_a', ['a', 'i']], ['inp_b', ['b', 'i']], ['inp_c', ['c', 'i']]]
  symbols = ['a', 'i', 'a', 'i']
  assert_grammar_is_working(rule_set,True,symbols)
def test_input_is_a_list_of_elements_2():
  rule_set = [['input', ['input', 'input_el']], ['input', ['input_el']], ['input_el', ['inp_a']], ['input_el', ['inp_b']], ['input_el', ['inp_c']], ['inp_a', ['a', 'i']], ['inp_b', ['b', 'i']], ['inp_c', ['c', 'i']]]
  symbols = ['a', 'i', 'b', 'i']
  assert_grammar_is_working(rule_set,True,symbols)
def test_input_is_a_list_of_elements_3():
  rule_set = [['input', ['input', 'input_el']], ['input', ['input_el']], ['input_el', ['inp_a']], ['input_el', ['inp_b']], ['input_el', ['inp_c']], ['inp_a', ['a', 'i']], ['inp_b', ['b', 'i']], ['inp_c', ['c', 'i']]]
  symbols = ['a', 'i', 'c', 'i']
  assert_grammar_is_working(rule_set,True,symbols)
def test_input_is_a_list_of_elements_4():
  rule_set = [['input', ['input', 'input_el']], ['input', ['input_el']], ['input_el', ['inp_a']], ['input_el', ['inp_b']], ['input_el', ['inp_c']], ['inp_a', ['a', 'i']], ['inp_b', ['b', 'i']], ['inp_c', ['c', 'i']]]
  symbols = ['i', 'a']
  assert_grammar_is_working(rule_set,False,symbols)
