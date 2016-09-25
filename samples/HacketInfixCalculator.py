"""
  This is an example for HacketGenerator: an "infix" calculator with 
  infite precision (mpmath is required https://github.com/fredrik-johansson/mpmath)
"""
import readline,mpmath as mp
from context import sabine
from sabine.HacketGenerator import HacketGenerator
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine import NFAlib
from sabine.nfa import NFA

prompt=">> "
trace_parsing=False
variables = { }


class Reducer:
  def __init__(self):
    pass

  def accept(self,value):
    if value.imag == 0:
      print  ">",value.real
    elif value.real == 0:
      print  ">",value.imag,"j"
    else:
      print ">",value
     

  def reduce_sum(self,symb,values):
    assert(len(values)==3)
    return values[0] + values[2]

  def reduce_mul(self,symb,values):
    assert(len(values)==3)
    return values[0] * values[2]

  def reduce_div(self,symb,values):
    assert(len(values)==3)
    return values[0] / values[2]

  def reduce_diff(self,symb,values):
    assert(len(values)==3)
    return values[0] - values[2]

  def reduce_par(self,symb,values):
    return values[1]

  def resolve_var(self,symb,values):
    assert(len(values)==1)
    var_name = values[0]
    if var_name in variables:
      return variables[var_name]
    print "Warning: undefined variable '%s'"%var_name
    return mp.mpf(1.)

  def resolve_img(self,symb,values):
    if len(values)==2 :
      return mp.mpc(imag=values[0].real)
    else:
      return mp.mpc(imag=1)

  def reduce_assign(self,symb,values):
    var_name = values[0]
    var_value = values[2]
    variables[var_name] = var_value
    return var_value


def generate_parser():

  def mp_const(str_value):
    return mp.mpc(str_value)

  sem_mgr = SemanticValuesManager()
  sem_mgr.register_semantic_type( "mp_const", mp_const )

  generator = HacketGenerator(
      "HacketInfixCalculator",
      accept_action = "accept",
      tokens = [
          ["j",       NFA.i("j"), None ],
          ["FNUM",    NFAlib.float_const(),    "mp_const"],
          ["INUM",    NFAlib.int_const(),      "mp_const"],
          ["ident",   NFAlib.c_identifier(),    "string"],
          ["blanks",  NFA.plus(NFAlib.space()), HacketGenerator.Ignore ],
          ["+",       NFA.i("+"), None ],
          ["-",       NFA.i("-"), None ],
          ["*",       NFA.i("*"), None ],
          ["/",       NFA.i("/"), None ],
          ["(",       NFA.i("("), None ],
          [")",       NFA.i(")"), None ],
          ["=",       NFA.i("="), None ],
        ],
      grammar = [
          [ "input", [ "expr" ],    ],
          [ "input", [ "assign" ],    ],
          [ "expr",  [ "expr", "+", "expr" ], "reduce_sum" ],
          [ "expr",  [ "expr", "-", "expr" ], "reduce_diff" ],
          [ "expr",  [ "expr", "*", "expr" ], "reduce_mul" ],
          [ "expr",  [ "expr", "/", "expr" ], "reduce_div" ],
          [ "expr",  [ "(", "expr", ")" ],    "reduce_par" ],
          [ "expr",  [ "ident"  ],            "resolve_var" ],
          [ "expr",  [ "NUM" ],    ],
          [ "expr",   [ "NUM", "j" ],          "resolve_img" ],
          [ "expr",   [ "j" ],          "resolve_img" ],

          [ "NUM",   [ "FNUM" ],    ],
          [ "NUM",   [ "INUM" ],    ],

          [ "assign",   [ "ident", "=", "expr" ],          "reduce_assign" ],

       ],
       associativity = [
        [ HacketGenerator.ASSOC_LEFT, [ "*", "/" ] ],
        [ HacketGenerator.ASSOC_LEFT, [ "+", "-" ] ],
       ],
       type_manager = sem_mgr,
       reducer = Reducer(),
    )
  return generator.generate()


parser=generate_parser()
while True:
 try:
   line = raw_input(prompt)
 except EOFError:
  print 
  break
 if line == 'stop':
   break
 if line != "":
   parser.parseString(line + " ",trace_parsing)

print "Bye"



