import sys,unittest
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

#def run_single_test(rules,input,descr):
#  expected = input[0]
#  input = input[1]
#  print "Running: '%s'"%descr,
#  grammar, pda = produce_grammar_and_pda(rules)
#  result, descr = pda.run(input,trace_run=False)
#  if result != expected:
#    print "fail (%s)"%descr
#    print "*** GRAMMAR ***"
#    grammar.describe()
#    print "*** INPUT ***"
#    print input
#    return False
#  else:
#    print "SUCCESS"
#    return True

class GrammarWithEmptyRules(unittest.TestCase):
    pass

def test_generator(rule_set,expected,inp):
    def test(self):
      grammar, pda = produce_grammar_and_pda(rule_set)
      result, descr = pda.run(inp,trace_run=False)
      self.assertEqual(expected, result)
      return None
    return test


if __name__ == '__main__':
  for t in test_sets:
      set_name = t[0].replace(" ","_")
      rule_set = t[1]
      inputs = t[2]
      n = 0
      for inp in inputs:
        test_name = "test_%s_%d"%(set_name,n)
        expected = inp[0]
        symbols = inp[1]
        test_function = test_generator(rule_set,expected,symbols)
        setattr(GrammarWithEmptyRules, test_name, test_function)
        n = n + 1
  unittest.main()


