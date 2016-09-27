"""
  GabrielGenerator is generator that reads in description of a grammar (with tokens and productions)
  from a file.

  This generator is using HacketGenerator to generate its own parser for the grammar.

  Description of the source grammar.



"""

import NFAlib
from nfa import NFA
from HacketGenerator import HacketGenerator
from SemanticValuesManager import SemanticValuesManager

class __Reducer:
  def __init__(self):
    productions = [ ]

  def accept(self,value):
    print "Accepted: ",value

  def __append_symb_prod(self,lst):
    LH = lst[0]
    assert(type(LH)==type(""))
    for idx in range(1,len(lst)-1):
      print "     ",lst[idx]

  def reduce_input(self,symbol,values):
    if len(values) == 1:
      print "--->",values[0]
    elif len(values) == 2:
      print "--->",values[1]

  def reduce_el_sequence_1(self,symbol,values):
    assert(len(values) == 1)
    return [values[0]]

  def reduce_el_sequence_2(self,symbol,values):
    assert(len(values) == 2)
    values[0].append(values[1])
    return values[0]

  def reduce_prod_def_1(self,symbol,values):
    assert(len(values) == 3)
    LH = values[0]
    RH = values[1]
    ret = [ LH,[RH]]
    return ret

  def reduce_prod_def_2(self,symbol,values):
    assert(len(values) == 4)
    ret = [values[1]]
    ret.extend(values[2])
    return [ values[0], ret ]

  def reduce_prod_list(self,symbol,values):
    assert(len(values) == 2)
    return values[1]

  def reduce_prod_tail_1(self,symbol,values):
    assert(len(values) == 2)
    return [values[1]]

  def reduce_prod_tail_2(self,symbol,values):
    assert(len(values) == 3)
    ret = [ values[1] ]
    ret.extend(values[2])
    return ret

  def reduce_same(self,symbol,values):
    print "REDUCING (%s) from "%(symbol),values
    return values[0]

__grammar = [
        # rules for productions
        [ "input",                [ "input_element"  ],                               "reduce_input" ],
        [ "input",                [ "input",  "input_element" ],                      "reduce_input" ],
        [ "input_element",        [ "production_def" ],                               "reduce_same" ],
        [ "input_element",        [ "token_def" ],                                    "reduce_same" ],
        [ "production_def",       [ "ident", "prod_def_head", ";" ],                  "reduce_prod_def_1" ],
        [ "production_def",       [ "ident", "prod_def_head", "prod_def_tail", ";" ], "reduce_prod_def_2" ],
        [ "prod_def_head",        [ ':', "el_sequence" ],                             "reduce_prod_list"  ],
        [ "prod_def_tail",        [ '|', "el_sequence" ],                             "reduce_prod_tail_1"  ],
        [ "prod_def_tail",        [ '|', "el_sequence", "prod_def_tail" ],            "reduce_prod_tail_2"  ],
        [ "el_sequence",          [ "ident" ],                                        "reduce_el_sequence_1"],
        [ "el_sequence",          [ "el_sequence", "ident" ],                         "reduce_el_sequence_2"],

        # rules for token
        [ "token_def",            [ "ident", "tk_is", "reg_expr" ],                  "reduce_same"],

        [ "reg_expr",             [ "regexp_2" ],    "reduce_same" ],
        [ "reg_expr",             [ "regexp_2", "|", "regexp_2" ],    "reduce_same" ],

        [ "regexp_2",             [ "regexp_1"  ],    "reduce_same" ],
        [ "regexp_2",             [ "regexp_2", "regexp_1" ],    "reduce_same" ],

        [ "regexp_1",             [ "regexp_0" ],    "reduce_same" ],
        [ "regexp_1",             [ "regexp_0", "*" ],    "reduce_same" ],
        [ "regexp_1",             [ "regexp_0", "+" ],    "reduce_same" ],
        [ "regexp_1",             [ "regexp_0", "?" ],    "reduce_same" ],
        [ "regexp_1",             [ "regexp_0", "repeat" ],    "reduce_same" ],

        [ "regexp_0",             [ "quoted_string" ], "reduce_same" ],
        [ "regexp_0",             [ "char_const" ], "reduce_same" ],

        [ "repeat",             [ "{", "number", "}" ] , "reduce_same" ],
        [ "repeat",             [ "{", "number", ",", "}" ] , "reduce_same" ],
        [ "repeat",             [ "{", "number", ",", "number", "}" ] , "reduce_same" ],
      ]

__tokens = [
        ["ident",         NFAlib.c_identifier(),    "string"],
        ["tk_token",      NFA.s("%token"),          None ],
        ["blanks",        NFA.plus(NFAlib.space()), HacketGenerator.Ignore ],
        ["char_const",    NFAlib.char_const(),      "char_const" ],
        ["number",        NFAlib.int_const(),      "int_const" ],
        ["quoted_string", NFAlib.quoted_string(),  "string_literal" ],

        #  punctuation
        ["tk_is",       NFA.s(":="),              None ],
        ["|",           NFA.i("|"),               None ],
        [";",           NFA.i(";"),               None ],
        [":",           NFA.i(":"),               None ],
        ["'",           NFA.i("'"),               None ],

        ["*",           NFA.i("*"),               None ],
        ["+",           NFA.i("+"),               None ],
        [",",           NFA.i(","),               None ],
        ["{",           NFA.i("{"),               None ],
        ["}",           NFA.i("}"),               None ],
        ["?",           NFA.i("?"),               None ],
      ]
    
#def __init__(self,name,tokens,grammar,associativity,type_manager,reducer,accept_action,options=None):
__generator = HacketGenerator(
    "test",
     tokens = __tokens,
     grammar = __grammar,
     associativity = None,
     accept_action = "accept",
     type_manager = SemanticValuesManager(),
     reducer = __Reducer(),
     options = None #options
  )

if __name__ == "__main__":
  try: 
    parser = __generator.generate()
  except ValueError as e:
    print "ERROR:", e
    sys.exit(1)
  parser.parseString("""
 terza := "hello"
 lallo : fuffo  prima
      | rallo  seconda
      | rallo_3 terza
      ; 
 fanno : rico_1 rico_1 ;
""",False);

