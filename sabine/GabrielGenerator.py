"""
  ** About **

    GabrielGenerator is generator that reads in description of a grammar (with tokens and productions)
    from a file.

    This generator is using HacketGenerator to generate its own parser for the grammar.


    Apart from the feature of source the grammar from a file, GabrielGenerator is also 
    this features wit respect to HacketGenerator:

    - Productions is expressed with an EBNF-like notation instead of BNF-line as Hacket
    - Empty productions can be used 

  ** Description of the source grammar. **

"""

import NFAlib,sys,getopt
from nfa import NFA
from HacketGenerator import HacketGenerator
from SemanticValuesManager import SemanticValuesManager

class __Reducer:
  def __init__(self):
    self.productions = [ ]
    self.tokens = [ ]
    self.fragments = { }

  def accept(self,value):
    print "Accepted: "
    print "Tokens:"
    for token in self.tokens:
      print "  -> ",token
    print "Productions:"
    for prod in self.productions:
      print " -->",prod
    generator = HacketGenerator(
        "test",
         tokens = self.tokens,
         grammar = self.productions,
         associativity = None,
         accept_action = None,
         type_manager = SemanticValuesManager(),
         reducer = None,
         options = None #options
      )

  def __append_symb_prod(self,lst):
    LH = lst[0]
    rght = lst[1]
    assert(type(LH)==type(""))
    for r in rght:
      self.productions.append([LH,r])

  def reduce_input(self,symbol,values):
    if len(values) == 1:
      pass #print "--->",values[0]
    elif len(values) == 2:
      pass #print "--->",values[1]

  def reduce_el_sequence_1(self,symbol,values):
    assert(len(values) == 1)
    return [values[0]]

  def reduce_el_sequence_2(self,symbol,values):
    assert(len(values) == 2)
    values[0].append(values[1])
    return values[0]

  def reduce_prod_def(self,symbol,values):
    self.__append_symb_prod(values[0])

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

  def reduce_token_definition(self,symbol,values):
    if len(values) == 4 and values[0] == None:
      frag_name = values[1]
      frag_nfa = values[3]
      self.fragments[frag_name] = frag_nfa
    else:  
      if len(values) == 4:
        sem_type = values[3]
        if sem_type == None:
          sem_type = HacketGenerator.Ignore
      else:
        sem_type = None
      token_def = [ values[0], values[2], sem_type ]
      self.tokens.append(token_def)

  def reduce_quoted_string(self,symbol,values):
    return NFA.s(values[0])

  def reduce_char_const(self,symbol,values):
    return NFA.i(values[0])

  def reduce_par(self,symbol,values):
    return values[1]

  def reduce_fragment(self,symbol,values):
    frag_name = values[1]
    if frag_name not in self.fragments:
      raise ValueError( "Error: undefined fragment '%s'"%frag_name)
    return self.fragments[frag_name]

  def reduce_sem_type(self,symbol,values):
    return values[1]

  def reduce_char_set(self,symbol,values):
    return NFA.chars_set(values[1])

  def reduce_negate_char_set(self,symbol,values):
    return NFAlib.exclude_char_set(values[1])

  def reduce_sequence(self,symbol,values):
    if type(values[0]) == type([]):
      return NFA.sequence(values[0])
    return values[0]

  def reduce_alternative(self,symbol,values):
    if len(values[0]) == 1:
      return values[0][0]
    return NFA.alternative(values[0])

  def print_me(self,symbol,values):
    return values[0]

  def reduce_regexp_2(self,symbol,values):
    if type(values[0]) == type([]):
      values[0].append(values[1])
      return values[0]
    ret = [ values[0], values[1] ]
    return ret
 
  def reduce_star(self,symbol,values):
    return NFA.star(values[0])

  def reduce_plus(self,symbol,values):
    return NFA.plus(values[0])

  def reduce_question_mark(self,symbol,values):
    return NFA.optional(values[0])

  def reduce_repeat(self,symbol,values):
    nfa = values[0]
    rep = values[1]
    if type(rep) == type(1):
      v = [ ]
      for i in range(rep):
        v.append(nfa)
      return NFA.sequence(v)
    if len(rep) == 1:
      v = [ ]
      for i in range(rep[0]):
        v.append(nfa)
      v.append(NFA.star(nfa))
      return NFA.sequence(v)
    raise AssertionError("Not implemented")

  def reduce_interval(self,symbol,values):
    l = len(values)
    if l == 3:
      return values[1]
    elif l == 4:
      return [ values[1] ]
    elif l == 5:
      return [ values[1], values[3] ]

  def reduce_sep_list(self,symbol,values):
    if len(values) == 1:
      lst =  [values[0]]
    elif len(values) == 3:
      lst = values[0] 
      lst.append(values[2])
    else:
      raise AssertionError("Something gone wrong with this grammar")
    return lst

  def reduce_list(self,symbol,values):
    if len(values) == 1:
       lst = [values[0]]
    elif len(values) == 2:
       lst = values[0]
       lst.append(values[1])
    else:
      raise AssertionError("Something gone wrong with this grammar")
    return lst

  def reduce_char_set_element(self,symbol,values):
    if len(values) == 3:
      ret = [ values[0], values[2] ]
    elif len(values) == 1:
      ret = values[0]
    return ret



__grammar = [
        [ "input",                [ "input_element"  ],                               "reduce_input" ],
        [ "input",                [ "input",  "input_element" ],                      "reduce_input" ],
        [ "input_element",        [ "production_def" ],                               "reduce_prod_def"],
        [ "input_element",        [ "token_def" ],                                    ],

        # rules for productions ########################################################
        [ "production_def",       [ "ident", "prod_def_head", ";" ],                  "reduce_prod_def_1" ],
        [ "production_def",       [ "ident", "prod_def_head", "prod_def_tail", ";" ], "reduce_prod_def_2" ],
        [ "prod_def_head",        [ ':', "el_sequence" ],                             "reduce_prod_list"  ],
        [ "prod_def_tail",        [ '|', "el_sequence" ],                             "reduce_prod_tail_1"  ],
        [ "prod_def_tail",        [ '|', "el_sequence", "prod_def_tail" ],            "reduce_prod_tail_2"  ],
        [ "el_sequence",          [ "ident_and_op" ],                                        "reduce_el_sequence_1"],
        [ "el_sequence",          [ "el_sequence", "ident_and_op" ],                         "reduce_el_sequence_2"],

        ["ident_and_op", [ "par_exp", "*" ] ],
        ["ident_and_op", [ "par_exp", "?" ] ],
        ["ident_and_op", [ "par_exp", "+" ] ],
        ["ident_and_op", [ "par_exp"] ],

        [ "par_exp", [ "(", "or_sequence", ")" ] ],
        [ "par_exp", [ "simple_exp_list" ] ],

        [ "or_sequence", [ "simple_exp_list" ] ],
        [ "or_sequence", [ "or_sequence", "|", "simple_exp_list"] ],

        [ "simple_exp_list", [ "simple_exp_list", "simple_exp" ] ],
        [ "simple_exp_list", [ "simple_exp" ] ],

        ["simple_exp", [ "char_const"] ],
        ["simple_exp", [ "ident"] ],
        ["simple_exp", [ "single_quoted_string"] ],
        ["simple_exp", [ "ident_and_op"] ],

        # rules for token ##############################################################
        [ "token_def",            [ "ident", "tk_is", "alternative", "sem_type" ],  "reduce_token_definition"],
        [ "token_def",            [ "ident", "tk_is", "alternative", "tk_ignore" ], "reduce_token_definition"],
        [ "token_def",            [ "ident", "tk_is", "alternative"  ],             "reduce_token_definition"],
        [ "token_def",            [ 'tk_fragment', "ident", "tk_is", "alternative"  ],             "reduce_token_definition"],


        [ "sem_type", [ "<", "ident", ">" ], "reduce_sem_type" ],

        # alternative
        [ "alternative",          [ "reg_expr" ], "reduce_alternative" ],
        [ "reg_expr",             [ "sequence" ],  "reduce_sep_list"   ],
        [ "reg_expr",             [ "reg_expr", "|", "sequence" ],"reduce_sep_list" ],

        # sequence
        [ "sequence",             [ "regexp_2"  ], "reduce_sequence" ],
        [ "regexp_2",             [ "regexp_1"  ], ],
        [ "regexp_2",             [ "regexp_2", "regexp_1" ], "reduce_regexp_2"  ],

        # operators
        [ "regexp_1",             [ "regexp_0" ]],
        [ "regexp_1",             [ "regexp_0", "*" ], "reduce_star"],
        [ "regexp_1",             [ "regexp_0", "+" ], "reduce_plus"],
        [ "regexp_1",             [ "regexp_0", "?" ], "reduce_question_mark" ],
        [ "regexp_1",             [ "regexp_0", "repeat" ], "reduce_repeat" ],

        [ "regexp_0",             [ "quoted_string" ],  "reduce_quoted_string"],
        [ "regexp_0",             [ "char_const" ],  "reduce_char_const"],
        [ "regexp_0",             [ "[", "char_set", "]" ], "reduce_char_set"  ],
        [ "regexp_0",             [ "tk_negate_set", "char_set", "]" ], "reduce_negate_char_set"  ],
        [ "regexp_0",             [ "(", "alternative", ")" ], "reduce_par"  ],
        [ "regexp_0",             [ "@", "ident" ], "reduce_fragment"  ],

        [ "repeat",             [ "{", "number", "}" ] , "reduce_interval" ],
        [ "repeat",             [ "{", "number", ",", "}" ], "reduce_interval"   ],
        [ "repeat",             [ "{", "number", ",", "number", "}" ] , "reduce_interval"],

        ["char_set",["char_set_element"], "reduce_list"],
        ["char_set",["char_set","char_set_element"], "reduce_list"],

        ["char_set_element",["char_const"], "reduce_char_set_element"],
        ["char_set_element",["char_const","double_dot","char_const"], "reduce_char_set_element"],

      ]

__tokens = [
        ["tk_token",      NFA.s("%token"),          None ],
        ["tk_ignore",      NFA.s("%ignore"),          None ],
        ["tk_fragment",NFA.s("%fragment"),              None ],

        ["blanks",        NFA.plus(NFAlib.space()), HacketGenerator.Ignore ],
        ["char_const",    NFAlib.char_const(),      "char_const" ],
        ["number",        NFAlib.int_const(),      "int_const" ],
        ["quoted_string", NFAlib.quoted_string(),  "string_literal" ],
        ["single_quoted_string", NFAlib.single_quoted_string(),  "string_literal" ],
        ["cpp_style_comment", NFAlib.cpp_style_comment(), HacketGenerator.Ignore ],

        #  punctuation
        ["tk_is",       NFA.s(":="),              None ],
        ["tk_negate_set",NFA.s("~["),              None ],
        ["|",           NFA.i("|"),               None ],
        ["@",           NFA.i("@"),               "string" ],
        [";",           NFA.i(";"),               None ],
        [":",           NFA.i(":"),               None ],
        ["'",           NFA.i("'"),               None ],
        ["-",           NFA.i("-"),               None ],
        ["[",           NFA.i("["),               None ],
        ["]",           NFA.i("]"),               None ],
        ["(",           NFA.i("("),               None ],
        [")",           NFA.i(")"),               None ],
        ["<",           NFA.i("<"),               None ],
        [">",           NFA.i(">"),               None ],

        ["*",           NFA.i("*"),               None ],
        ["+",           NFA.i("+"),               None ],
        [",",           NFA.i(","),               None ],
        ["{",           NFA.i("{"),               None ],
        ["}",           NFA.i("}"),               None ],
        ["?",           NFA.i("?"),               None ],
        ["ident",         NFAlib.c_identifier(),    "string"],
        ["double_dot", NFA.s(".."), None ],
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
#   try:
#     opts, args = getopt.getopt(argv,"hi:o:",["ifile=","ofile="])
#   except getopt.GetoptError:
#     sys.exit(2)
  opt_trace = False
  parser.parseFile("sabine/grammars/lua.sg",opt_trace)

