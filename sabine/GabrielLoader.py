from __future__ import print_function
"""
  ** About **

    GabrielLoader is a loader that reads in description of a grammar (with tokens and productions)
    from a file.

    This loader is using HacketGenerator to generate its own parser for the grammar of the grammar... :P


    Apart from the feature of source the grammar from a file, GabrielLoader has also 
    this features with respect to HacketGenerator:

    - Productions is expressed with an EBNF-like notation instead of BNF-line as Hacket
    - Empty productions can be used 

  ** Description of the source grammar. **

"""
import sys,getopt,pprint
from copy import deepcopy

from . import NFAlib as NFAlib
from .nfa import NFA
from sabine.HacketGenerator import HacketGenerator
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.Ignore import Ignore,ActionLiteral,MoreInput,ContextDepToken

class CodeBlock(object):
  def __init__(self,text,filename,line):
    self.text = text
    self.line = line
    self.filename = filename

  def __str__(self):
    return self.text
 
  def __len__(self):
    return len(self.text)

class SyntaxOperator(object):
  def __init__(self,sep=None,oper=None):
    self.descr = None
    if type(sep)!=type(""):
      sep = ""
    if type(oper) != type("") and oper != None:
      oper = None
    self.sep = sep
    self.oper = oper
  def append(self,el):
    self.lst.append(el)
    self.descr = None
  def __calc_descr(self):
    ret = self.sep.join(map(str,self.lst))
    if self.oper != None:
#if False and len(self.lst) == 1 and type(self.lst[0]) == type(""):
#        ret =  ret + self.oper
#      else:
        ret = "(" + ret +  ")" + self.oper
    return ret
  def __str__(self):
    return self.__repr__()
  def __repr__(self):
    if self.descr == None:
      self.descr = self.__calc_descr()
    return self.descr

class Alternative(SyntaxOperator):
  cnt = 0
  def __init__(self,lst):
    assert(type(lst)!=type([]))
    super(Alternative, self).__init__("|")
    self.lst = [lst]
  def get_name(self):
    return "alternative"
  def handle(self,LH):
    ret_v = [ ]
    for p in self.lst:
      ret_v.append([LH,p])
    return ret_v

class Sequence(SyntaxOperator):
  cnt = 0
  def __init__(self,lst):
    super(Sequence, self).__init__(" ")
    self.lst = deepcopy(lst)
    self.__prec_symb = None
  def get_name(self):
    return "sequence"
  def set_prec_symb(self,symb):
    self.__prec_symb = symb
  def get_prec_symb(self):
    return self.__prec_symb
  def handle(self,LH):
    seq = [ ]
    ret_v = [ LH, seq ]
    for p in self.lst:
      seq.append(p)
    return [ ret_v ]

class Star(SyntaxOperator):
  """
    Star is an operator returning the following:

    from:
      LH : *(OP)

    TO:

      LH , [ ]
      LH , [ LH OP ]

  """
  cnt = 0
  def __init__(self,lst,rdl_h,rdl_t):
    super(Star, self).__init__(oper="*")
    assert(lst != None)
    if type(lst) != type([]):
      lst = [lst]
    self.lst = deepcopy(lst)
    self.rdl_h = rdl_h
    self.rdl_t = rdl_t
  def get_name(self):
    return "star"
  def handle(self,LH):
    rule = [ LH ]
    rule.extend(self.lst)
    ret_t = [ [ LH, [], self.rdl_h], [ LH, rule, self.rdl_t] ]
    return ret_t

class Question(SyntaxOperator):
  """ 
    Question is an operator returning the following:

      from:
        LH: [?(OP)]

      to:
        LH : [ ]
           | [ OP ]
  """
  cnt = 0
  def __init__(self,lst):
    super(Question, self).__init__(oper="?")
    if type(lst) != type([]):
      lst = [lst]
    self.lst = deepcopy(lst)
  def get_name(self):
    return "question"
  def handle(self,LH):
    ret_v = [ [ LH, [] ], [ LH , self.lst] ]
    return ret_v

class Plus(SyntaxOperator):
  """
    Question is an operator returning the following:

      from:
        LH: [?(OP)]

      to:
        LH : [ OP ]
           | [ LH OP ]
  """
  cnt = 0
  def __init__(self,lst):
    super(Plus, self).__init__(oper="+")
    if type(lst) != type([]):
      lst = [lst]
    self.lst = deepcopy(lst)
    self.descr = "%s+"%lst

  def get_name(self):
    return "plus"

  def handle(self,LH):
    rule = [LH]
    rule.extend(self.lst)
#    rule_first = ActionLiteral(""" printf("Starting the list %d\\n",$size); """)
#    rule_second = ActionLiteral(""" printf("Continuing the list %d\\n",$size); """)
#    ret_v = [ [ LH, self.lst, rule_first ], [ LH, rule, rule_second ] ]
    ret_v = [ [ LH, self.lst ], [ LH, rule ] ]
    return ret_v

class __Reducer:
  auto_rule_cnt = 0
  def __init__(self):
    self.reset()

  def reset(self):
    self.grammar_name = "grammar"
    self.first_symbol = None

    # parser stuff
    self.productions = [ ]
    self.raw_productions = [ ]
    self.symb_precedence = [ ]
    self.rule_precedence = { }
    self.accept_action = None
    self.nonterminal_types = { }
    self.sem_types_def = { }

    self.types = { }
    self.token_actions = { "$default": {} }

    self.auto_rule_symb_descr = { }

    self.semcontext = ""

    # tokenizer stuff
    self.automatic_tokens_idx = { }
    self.automatic_tokens = [ ]
    self.tokens = [ ]
    self.tokenizers = { }
    self.fragments = { }
    self.current_tokenizer = None

    # reduce list
    self.reduce_list_head = "reduce_list_head"
    self.reduce_list_tail = "reduce_list_tail"

    self.precode = []
    self.postcode = []

    self.verbose = False

  def accept(self,value):
    if self.verbose:
      print ("Cooking productions")
    self.__cook_productions(False)
    if self.verbose:
      print ("Cooking last actions")
    self.__cook_last_action(False)
    if self.verbose:
      print ("Cooking precedence")
    self.__cook_precedence()

    all_tokens = self.automatic_tokens + self.tokens
    all_productions = self.productions
    all_types = self.types #self.types.items()

    if len(all_productions) == 0:
      raise ValueError("Error: no productions in this grammar")

    if self.first_symbol == None:
      self.first_symbol = all_productions[0][0]

    grammar_data = {
      "name" : self.grammar_name,
      "tokens" : all_tokens,
      "grammar" : all_productions,
      "symb_precedence": self.symb_precedence,
      "rule_precedence": self.rule_precedence,
      "first_symbol": self.first_symbol,
      "accept_action": self.accept_action,
      "symb_descr": self.auto_rule_symb_descr,
      "types": all_types,
      "tokenizers": self.tokenizers,
      "token_actions": self.token_actions,
      "nonterminal_types": self.nonterminal_types,
      "semanthic_context": self.semcontext,
      "precode": self.precode,
      "postcode": self.postcode
    } 
    return grammar_data

  def __get_auto_rule_symbol(self,obj):
    symb = "auto_%d"%self.auto_rule_cnt
    self.auto_rule_cnt = self.auto_rule_cnt + 1
    self.auto_rule_symb_descr[symb] = "%s"%obj
    return symb

  def __add_to_prefixes(self,prefixes,symb):
    if len(prefixes) == 0:
      prefixes.append([symb])
    else:
      for p in prefixes:
        p.append(symb)

  def __duplicate_prefixes(self,prefixes,symbol):
    if len(prefixes) == 0:
      return  [ [], [symbol] ]
    else:
      new_prefixes = [ ]
      for p in prefixes:
        new_prefixes.append(deepcopy(p))
        p.append(symbol)
        new_prefixes.append(p)
      return new_prefixes

  def __cook_precedence(self):
    for prec in self.symb_precedence:
      for idx in range(len(prec[1])):
        el = prec[1][idx]
        if type(el) == type([]):
          assert(len(el)==1)
          prec[1][idx] = el[0]
        else:
          symb = self.__get_automatic_token(el)
          if symb == None:
            print ("Warning: discarding literal '%s' from precedence"%el)
          else:
            prec[1][idx] = symb

  def __cook_nullable_symbols(self,trace_cooking=False):
    prod_1 = self.productions
    prod_2 = [ ]
    s_idx = 0
    while s_idx < len(self.nullable_symbols):
      symb = self.nullable_symbols[s_idx]
      if trace_cooking:
        print ("Checking nullable: '%s'"%symb)

      for prod in prod_1:
        
        LH = prod[0]
        RH = prod[1]
        if len(prod) == 3:
          action = prod[2]
        else:
          action = None

        prefixes = [ ]
        for s in RH:
          if s == symb:
            prefixes = self.__duplicate_prefixes(prefixes,s)
          else:
            self.__add_to_prefixes(prefixes,s)
        if trace_cooking:
          if action:
            print ("  from ",prod," action ",action)
          else:
            print ("  from ",prod)
        for p in prefixes:
          if len(p) == 0:
            if LH not in self.nullable_symbols_idx:
              self.nullable_symbols_idx[LH] = "YES"
              self.nullable_symbols.append(LH)
          else:
            if action:
              rule = [LH, p, action]
            else:
              rule = [LH, p]
            prod_2.append(rule)
            if trace_cooking:
              print ("    adding new rule: ",rule)

      prod_1 = prod_2
      prod_2 = [ ]
      s_idx = s_idx + 1
    self.productions = prod_1

  def __cook_last_action(self,trace_cooking=False):
    for prod in self.productions:
      RH = prod[1]
      if len(RH) == 0:
        continue
      last_symb = RH[-1]
      if trace_cooking:
        print ("FROM: ",prod)
      if type(last_symb) == type([]):
        v = last_symb
        RH[-1] = v[0]
        prod.append(v[1])
      if trace_cooking:
        print ("TO: ",prod)

  def __cook_productions(self,trace_cooking=False):
    idx = 0
    new_productions = [ ]
    self.raw_productions = deepcopy(self.productions)
    start_len = len(self.productions)
    if trace_cooking:
      pretty_printer = pprint.PrettyPrinter(depth=6, width=200)
    while idx < len(self.productions):
      prod = self.productions[idx]
      assert(len(prod) == 2 or len(prod) == 3)
      LH = prod[0]
      RH = prod[1]

      if type(RH) == type([]):
        for ridx in range(len(RH)):
          if trace_cooking:
            print ("\nElement '%s'"%RH[ridx],end='')
          if type(RH[ridx]) != type(""): 
            if type(RH[ridx]) == type([]):
              symb = RH[ridx]
              if trace_cooking:
                print (" is a vector")
              assert(len(symb) == 2)
              if type(symb[0]) != type(""):
                obj = symb[0]
                new_symb = self.__get_auto_rule_symbol(obj)
                symb[0] = new_symb
                self.productions.append([new_symb, obj])
            else:
              obj = RH[ridx]
              new_symb = self.__get_auto_rule_symbol(obj)
              RH[ridx] = new_symb
              self.productions.append([ new_symb, obj ])
        new_productions.append(prod)
      else:
        if trace_cooking:
          if idx >= start_len:
            is_new = "YES"
          else:
            is_new = "NO"
          print ("\n[%02d] [NEW?:%s] FROM RULE: "%(idx,is_new),[ LH, RH ])

        v = RH.handle(LH)

        if isinstance(RH,Sequence) and RH.get_prec_symb() != None and type(v) == type([]) and len(v) == 1:
          assert(type(v[0]) == type([]))
          v[0].append(RH.get_prec_symb())

        if trace_cooking:
          print ("   %s is returning"%(RH.get_name()))
          for p in v:
            print ("  ",end='')
            pretty_printer.pprint(p)

        self.productions.extend(v)
      idx = idx + 1

      #self.productions = new_productions
    self.productions = []
    for prod in new_productions:
      assert(type(prod) == type([]))
      if len(prod) == 2:
        self.productions.append(prod)
      else: # if len(prod) == 3
        idx = len(self.productions) + 1
        symb = prod[2]
        new_prod = [prod[0],prod[1]]
        self.rule_precedence[idx] = symb
        self.productions.append(new_prod)

  def __append_symb_prod(self,lst):
    LH = lst[0]
    rght = lst[1]
    assert(type(LH)==type(""))
    for r in rght:
      self.productions.append([LH,r])

  def reduce_input(self,symbol,values):
    if len(values) == 1:
      pass 
    elif len(values) == 2:
      pass 

  def reduce_sem_context(self,symbol,values):
    self.semcontext = values[1]

  def reduce_precode(self,symbol,values,locations):
    text = values[2][:-2]
    self.precode.append(CodeBlock(text,locations[1].filename,locations[1].line))

  def reduce_postcode(self,symbol,values,locations):
    text = values[2][:-2]
    self.postcode.append(CodeBlock(text,locations[1].filename,locations[1].line))

  def reduce_token_definition_more_input(self,symbol,values):
    if len(values) == 4 and values[0] == None:
      frag_name = values[1]
      frag_nfa = values[3]
      self.fragments[frag_name] = frag_nfa
    else:  
      if len(values) == 4:
        sem_type = values[3]
        if sem_type == None:
          sem_type = MoreInput
      else:
        sem_type = None
      token_def = [ values[0], values[2], sem_type ]
      if self.current_tokenizer != None:
        self.current_tokenizer.append(token_def)
      else:
        self.tokens.append(token_def)


  def add_token(self,token_def):
      if self.current_tokenizer != None:
        self.current_tokenizer.append(token_def)
      else:
        self.tokens.append(token_def)

  def add_token_action(self,token_name,action):

    tknzr_name = "$default"
    if self.current_tokenizer != None:
      tknzr_name = self.current_tokenizer_name

    if not self.token_actions.has_key(tknzr_name):
      self.token_actions[tknzr_name] = { }

    self.token_actions[tknzr_name][token_name] = action


  def reduce_token_definition_context(self,symbol,values):
    assert(len(values)==4)
    tok_name = values[0]
    tok_nfa = values[2]
    context_obj = values[3]
    token_def = [ tok_name, tok_nfa, context_obj ]
    self.add_token(token_def)
    self.add_token_action(tok_name,context_obj)
    for obj in context_obj.tokens:
      assert(len(obj)==2)
      if obj[1] == None:
        token_def = [ obj[0], None, Ignore ]
      else:
        token_def = [ obj[0], None, obj[1] ]
      self.add_token(token_def)

  def reduce_token_definition(self,symbol,values):
    if len(values) == 4 and values[0] == None:
      frag_name = values[1]
      frag_nfa = values[3]
      self.fragments[frag_name] = frag_nfa
    else:  
      if len(values) == 4:
        sem_type = values[3]
        if sem_type == None:
          sem_type = Ignore
      else:
        sem_type = None
      token_def = [ values[0], values[2], sem_type ]
      self.add_token(token_def)
#      if self.current_tokenizer != None:
#        self.current_tokenizer.append(token_def)
#      else:
#        self.tokens.append(token_def)

  def reduce_token_action(self,symbol,values):
    tknzr_name = "$default"
    if self.current_tokenizer != None:
      tknzr_name = self.current_tokenizer_name

    if not tknzr_name in self.token_actions:
      self.token_actions[tknzr_name] = { }

    symb_name = values[1]
    action = values[2]
    self.token_actions[tknzr_name][symb_name] = action

  def reduce_quoted_string(self,symbol,values):
    return NFA.s(values[0])

  def reduce_error_token(self,symbol,values):
    return "$error"


  def reduce_case_insensitive(self,symbol,values):
    return NFA.ic(values[1])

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

  def reduce_star(self,symbol,values):
    return NFA.star(values[0])

  def reduce_plus(self,symbol,values):
    return NFA.plus(values[0])

  def reduce_dot(self,symbol,values):
    return NFAlib.dot()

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

  def reduce_sep_list(self,symbol,values):
    if len(values) == 1:
       lst = [values[0]]
    elif len(values) == 3:
       lst = values[0]
       lst.append(values[2])
    else:
      raise AssertionError("Something gone wrong with this grammar")
    return lst

  def reduce_char_set_element(self,symbol,values):
    if len(values) == 3:
      ret = [ values[0], values[2] ]
    elif len(values) == 1:
      ret = values[0]
    return ret

  def __get_automatic_token(self,string):
    if string in self.automatic_tokens_idx:
      return self.automatic_tokens_idx[string]
    return None

  def __add_automatic_token(self,string):
    if string not in self.automatic_tokens_idx:
      if len(string) == 1:
        id = string
      else:
        i = len(self.automatic_tokens_idx)
        id = "tk_%i"%i
        self.auto_rule_symb_descr[id] = string
      self.automatic_tokens_idx[string] = id
      #self.automatic_tokens.append( [id, NFA.s(string), HacketGenerator.Ignore] )
      self.automatic_tokens.append( [id, NFA.s(string), None] )
      return id
    else:
      return self.automatic_tokens_idx[string]

  def reduce_prod_string(self,symbol,values):
    return self.__add_automatic_token(values[0])

  def reduce_token_with_type(self,symbol,values):
    if len(values) == 1:
      return [ values[0], None ]
    else:
      assert(len(values)==3)
      return [ values[0], values[2] ]

  def reduce_prod_ident(self,symbol,values):
    return values[0]

  def reduce_prod_star(self,symbol,values):
    return Star(values[0],self.reduce_list_head,self.reduce_list_tail)

  def reduce_prod_question(self,symbol,values):
    return Question(values[0])

  def reduce_prod_plus(self,symbol,values):
    return Plus(values[0])

  def reduce_prod_par(self,symbol,values):
    return values[1]

  def reduce_prod_def(self,symbol,values):
    assert(len(values)==4 or len(values)==5)
    if len(values) == 4:
      self.productions.append([values[0],values[2]])
    else:
      self.productions.append([values[0],values[3]])
      if values[0] not in self.nonterminal_types:
        self.nonterminal_types[values[0]] = values[1]
      else:
        raise ValueError("Setting twice the semanthic type for symbol '%s'"%values[0])

  def reduce_exp_with_action(self,symbol,values):
    if len(values) == 1:
      return values[0]
    return [ values[0], values[1] ]

  def reduce_prod_alternative(self,symbol,values):
    if len(values) == 1:
      return Alternative(values[0])
    else: # len(values) == 3
      values[0].append(values[2])
    return values[0]
 
  def reduce_prod_sequence_with_prec(self,symbol,values):
    assert(len(values) == 1 or len(values) == 3)
    if len(values) == 1:
      return values[0]
    else: # if len(values) == 3:
      assert(isinstance(values[2],Sequence))
      values[2].set_prec_symb(values[1])
      return values[2]
    assert(False)

  def reduce_prod_sequence(self,symbol,values):
    if len(values) == 1:
      return Sequence([values[0]])
    else: # len(values) == 2
      values[0].append(values[1])
    return values[0]

  def reduce_long_action_specifier(self,symbol,values,locations):
    text = values[1][:-2]
    return ActionLiteral(CodeBlock(text,locations[0].filename,locations[0].line))

  def reduce_action_specifier(self,symbol,values):
    if len(values) == 3:
      return values[1]
    return [values[1],values[3]]

  def reduce_precedence_left(self,symbol,values):
    self.symb_precedence.append([ HacketGenerator.ASSOC_LEFT, values[1]])

  def reduce_precedence_right(self,symbol,values):
    self.symb_precedence.append([ HacketGenerator.ASSOC_RITE, values[1]])

  def reduce_precedence_none(self,symbol,values):
    self.symb_precedence.append([ HacketGenerator.ASSOC_NONE, values[1]])

  def set_grammar_name(self,symbol,values):
    self.grammar_name = values[1]

  def set_accept_action(self,symbol,values):
    self.accept_action = values[1]

  def reduce_prec_ident(self,symbol,values):
     return  [ values[0] ]

  def reduce_list_specifier(self,symbol,values):
    print ("List:",values[1],values[3])

#  def reduce_label_list(self,symbol,values):
#    if len(values) == 1:
#      return [ values[0] ]
#    elif len(values) == 3: 
#      print values
#      values[2].append(values[0])
#      return values[2]
#    else:
#      assert(False)

  def reduce_context_dep(self,symbol,values):
    assert(len(values)==6)
    return ContextDepToken(values[2],values[5][:-2])

  def start_tokenizer_def(self,values):
    tokenizer_name = values[1]
    if tokenizer_name in self.tokenizers:
      tokenizer = self.tokenizers[tokenizer_name]
    else:
      tokenizer = [ ]
      self.tokenizers[tokenizer_name] = tokenizer
    self.current_tokenizer = tokenizer
    self.current_tokenizer_name = tokenizer_name

  def end_tokenizer_def(self,symbol,values):
    self.current_tokenizer = None

  def reduce_type(self,symbol,values):
    assert(len(values) == 8 or len(values) == 6)
    type_name     = values[1]
    target_type   = values[3]
    field         = values[5]
    if len(values) == 8:
      conv_function = values[7]
    else:
      conv_function = None
    if type_name in self.types:
      raise ValueError("Type: '%s' already defined"%(type_name))
    self.types[type_name] = [ target_type, field, conv_function ]

__grammar = [
        [ "input",                [ "input_element"  ],                               "reduce_input" ],
        [ "input",                [ "input",  "input_element" ],                      "reduce_input" ],

        [ "input_element",        [ "production_def" ],                               ],
        [ "input_element",        [ "accept_action" ],                               ],
        [ "input_element",        [ "grammar_name" ],                               ],
        [ "input_element",        [ "token_def" ],                                    ],
        [ "input_element",        [ "precedence_specifier" ]],
        [ "input_element",        [ "reduce_list_specifier" ]],
        [ "input_element",        [ "type_specifier" ]],
        [ "input_element",        [ "tokenizer_def" ]],
        [ "input_element",        [ "semanthic_context_def" ]],
        [ "input_element",        [ "precode_def" ]],
        [ "input_element",        [ "postcode_def" ]],
        [ "input_element",        [ "tk_token_action", "ident", "action_specifier" ], "reduce_token_action" ],

        [ "grammar_name",   [ "tk_grammar", "quoted_string" ], "set_grammar_name" ],
        [ "accept_action",  [ "tk_accept", "quoted_string" ], "set_accept_action" ],
#[ "type_specifier", [ "tk_type", "ident", "=", "quoted_string" ], "reduce_type" ],
        [ "type_specifier", [ "tk_type", "ident", "tk_target_type", "quoted_string", "tk_field", "ident", "tk_conv_function", "ident"  ], "reduce_type" ],
        [ "type_specifier", [ "tk_type", "ident", "tk_target_type", "quoted_string", "tk_field", "ident"  ], "reduce_type" ],

        [ "reduce_list_specifier", [ "tk_reduce_list", "ident", ",", "ident" ], "reduce_list_specifier"],

        [ "precedence_specifier", [ "tk_left", "prec_list" ], "reduce_precedence_left" ],
        [ "precedence_specifier", [ "tk_right", "prec_list" ], "reduce_precedence_right" ],
        [ "precedence_specifier", [ "tk_prec", "prec_list" ], "reduce_precedence_none" ],

        [ "prec_list", [ "prec_list", ",",  "prec_element" ], "reduce_sep_list" ],
        [ "prec_list", [ "prec_element" ], "reduce_sep_list" ],

        [ "prec_element", [ "ident" ], "reduce_prec_ident" ],
        [ "prec_element", [ "quoted_string" ] ],
        [ "prec_element", [ "single_quoted_string" ] ],
        [ "prec_element", [ "char_const" ] ],


        [ "semanthic_context_def", [ "tk_semcontext", "quoted_string" ], "reduce_sem_context" ],
        [ "precode_def", [ "tk_precode", "tk_open_action", "tk_close_action" ], "reduce_precode" ],
        [ "postcode_def", [ "tk_postcode", "tk_open_action", "tk_close_action" ], "reduce_postcode" ],

        # additional tokenizer
        [ "tokenizer_def",  [ "tk_tokenizer", [ "ident", "start_tokenizer_def"], "{", "tokenizer_def_list", "}"], "end_tokenizer_def" ],
        [ "tokenizer_def_list", [ "tokenizer_def_list", "tokenizer_def_element" ] ],
        [ "tokenizer_def_list", [ "tokenizer_def_element" ] ],
        [ "tokenizer_def_element", [ "token_def"  ] ],
        [ "tokenizer_def_element", [ "tk_token_action", "ident", "action_specifier" ], "reduce_token_action" ],

        # rules for productions ########################################################
        [ "action_specifier",       [ "<", "ident", ">" ], "reduce_action_specifier"],
        [ "action_specifier",       [ "<", "ident", ":" ,"ident", ">" ], "reduce_action_specifier"],
        [ "action_specifier",       [ "tk_open_action", "tk_close_action" ], "reduce_long_action_specifier"],

        [ "production_def",       [ "ident", ":", "prod_alternative", ";" ], "reduce_prod_def" ],
        [ "production_def",       [ "ident", "sem_type" ,":", "prod_alternative", ";" ], "reduce_prod_def" ],

        #[ "prod_alternative",       [ "prod_sequence" ], "reduce_prod_alternative" ],
        #[ "prod_alternative",       [ "prod_alternative", "|", "prod_sequence" ], "reduce_prod_alternative" ],


        [ "prod_alternative",       [ "prod_sequence_with_prec" ], "reduce_prod_alternative" ],
        [ "prod_alternative",       [ "prod_alternative", "|", "prod_sequence_with_prec" ], "reduce_prod_alternative" ],

        [ "prod_sequence_with_prec",[ "prod_sequence" ],                      "reduce_prod_sequence_with_prec" ],
        [ "prod_sequence_with_prec",[ "tk_prec", "ident",  "prod_sequence" ], "reduce_prod_sequence_with_prec" ],



        [ "prod_sequence",          [ "prod_exp_with_action" ], "reduce_prod_sequence" ],
        [ "prod_sequence",          [ "prod_sequence", "prod_exp_with_action" ], "reduce_prod_sequence" ],

        [ "prod_exp_with_action",    [ "prod_exp_1", "action_specifier" ], "reduce_exp_with_action"],
        [ "prod_exp_with_action",    [ "prod_exp_1"] , "reduce_exp_with_action"] ,

        [ "prod_exp_1", ["prod_exp_0"] ],
        [ "prod_exp_1", ["prod_exp_0", "*"], "reduce_prod_star" ],
        [ "prod_exp_1", ["prod_exp_0", "?"], "reduce_prod_question"],
        [ "prod_exp_1", ["prod_exp_0", "+"], "reduce_prod_plus"],

        [ "prod_exp_0", ["ident"], "reduce_prod_ident" ],
        [ "prod_exp_0", ["quoted_string"], "reduce_prod_string" ],
        [ "prod_exp_0", ["single_quoted_string" ], "reduce_prod_string"],
        [ "prod_exp_0", ["char_const" ], "reduce_prod_string"],
        [ "prod_exp_0", ["(", "prod_alternative" ,")"], "reduce_prod_par"],
        [ "prod_exp_0", [ "tk_error" ],  "reduce_error_token"],

        # rules for token ##############################################################
        [ "token_def",            [ "ident", "tk_is", "alternative", "sem_type" ],  "reduce_token_definition"],
        [ "token_def",            [ "ident", "tk_is", "alternative", "context_dep" ],  "reduce_token_definition_context"],
        [ "token_def",            [ "ident", "tk_is", "alternative", "tk_ignore" ], "reduce_token_definition"],
        [ "token_def",            [ "ident", "tk_is", "alternative", "tk_moreinput" ], "reduce_token_definition_more_input"],
        [ "token_def",            [ "ident", "tk_is", "alternative"  ],             "reduce_token_definition"],
        [ "token_def",            [ 'tk_fragment', "ident", "tk_is", "alternative"  ],             "reduce_token_definition"],

        [ "context_dep",          [ 'tk_context', "(", "tokens_with_type", ")", "tk_open_action", "tk_close_action" ], "reduce_context_dep" ],

        [ "tokens_with_type",           [ "tokens_with_type", ",", "token_with_type" ], "reduce_sep_list" ] ,
        [ "tokens_with_type",           [ "token_with_type" ],                          "reduce_sep_list" ] ,

        [ "token_with_type",           [ "ident", ":", "ident" ], "reduce_token_with_type" ] ,
        [ "token_with_type",           [ "ident" ],               "reduce_token_with_type" ] ,



        [ "sem_type", [ "<", "ident", ">" ], "reduce_sem_type" ],

        # alternative
        [ "alternative",          [ "reg_expr" ],"reduce_alternative" ],
        [ "reg_expr",             [ "sequence" ],"reduce_sep_list"   ],
        [ "reg_expr",             [ "reg_expr", "|", "sequence" ],"reduce_sep_list" ],

        # sequence
        [ "sequence",             [ "regexp_2"  ], "reduce_sequence" ],
        [ "regexp_2",             [ "regexp_1"  ], "reduce_list"],
        [ "regexp_2",             [ "regexp_2", "regexp_1" ], "reduce_list"  ],

        # operators
        [ "regexp_1",             [ "regexp_0" ]],
        [ "regexp_1",             [ "regexp_0", "*" ], "reduce_star"],
        [ "regexp_1",             [ "regexp_0", "+" ], "reduce_plus"],
        [ "regexp_1",             [ "regexp_0", "?" ], "reduce_question_mark" ],
        [ "regexp_1",             [ "regexp_0", "repeat" ], "reduce_repeat" ],

        [ "regexp_0",             [ "quoted_string" ],                        "reduce_quoted_string"],
        [ "regexp_0",             [ "char_const" ],                              "reduce_char_const"],
        [ "regexp_0",             [ "." ], "reduce_dot"],
        [ "regexp_0",             [ "[", "char_set", "]" ],                      "reduce_char_set"  ],
        [ "regexp_0",             [ "tk_negate_set", "char_set", "]" ],   "reduce_negate_char_set"  ],
        [ "regexp_0",             [ "(", "alternative", ")" ],                        "reduce_par"  ],
        [ "regexp_0",             [ "#", "quoted_string" ], "reduce_case_insensitive"  ],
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
        ["tk_context",      NFA.s("%context"),          None ],
        ["tk_moreinput",      NFA.s("%moreinput"),          None ],
        ["tk_token_action",      NFA.s("%tokenact"),          None ],
        ["tk_tokenizer",      NFA.s("%tokenizer"),          None ],
        ["tk_type",      NFA.s("%type"),          None ],
        ["tk_accept",      NFA.s("%accept"),          None ],
        ["tk_ignore",      NFA.s("%ignore"),          None ],
        ["tk_left",      NFA.s("%left"),          None ],
        ["tk_prec",      NFA.s("%prec"),          None ],
        ["tk_right",      NFA.s("%right"),          None ],
        ["tk_fragment",NFA.s("%fragment"),              None ],
        ["tk_grammar",NFA.s("%grammar"),              None ],
        ["tk_semcontext",  NFA.s("%semcontext"),          None ],
        ["tk_precode",  NFA.s("%precode"),          None ],
        ["tk_postcode",  NFA.s("%postcode"),          None ],
        ["tk_error",  NFA.s("%error"),          None ],

        ["tk_target_type",      NFA.s("%target-type"),    None ],
        ["tk_field",            NFA.s("%field"),          None ],
        ["tk_conv_function",    NFA.s("%conv-func"),     None ],

        ["#",           NFA.i("#"),               None ],
        ["tk_open_action",  NFA.s("%{"),          None ],

        ["tk_reduce_list",NFA.s("%list"),              None ],

        ["blanks",        NFA.plus(NFAlib.space()), Ignore ],
        ["char_const",    NFAlib.char_const(),      "char_const" ],
        ["number",        NFAlib.int_const(),      "int_const" ],
        ["quoted_string", NFAlib.quoted_string(),  "string_literal" ],
        ["single_quoted_string", NFAlib.single_quoted_string(),  "string_literal" ],
        ["cpp_style_comment", NFAlib.cpp_style_comment(), Ignore ],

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
        ["#",           NFA.i("#"),               None ],

        ["*",           NFA.i("*"),               "string" ],
        ["+",           NFA.i("+"),               "string" ],
        [",",           NFA.i(","),               None ],
        ["{",           NFA.i("{"),               None ],
        ["}",           NFA.i("}"),               None ],
        ["?",           NFA.i("?"),               "string" ],
        [".",           NFA.i("."),               None ],
        ["=",           NFA.i("="),               None ],
        ["ident",         NFAlib.c_identifier(),    "string"],
        ["double_dot", NFA.s(".."), None ],
      ]

__additional_tokenizers = {
  "long_action" : [
     ["tk_close_action", NFA.s("%}"),               "string" ],
     ["tk_action_long_string_2", NFA.i("\n"),               MoreInput ],
     ["tk_action_long_string", NFAlib.dot(),               MoreInput ],
   ]
}

__associativity = [
  [ HacketGenerator.ASSOC_LEFT, [ "ident" ] ]
]

__rule_assoc = {
    6: "ident",   # rule 7 assoc get the assoc as "<"
    7: "ident",   # rule 7 assoc get the assoc as "<"
    10: "ident",   # rule 7 assoc get the assoc as "<"
    11: "ident",   # rule 7 assoc get the assoc as "<"
}

__token_actions = {
  "$default" : {
    "tk_open_action": [ "pushtknr", "long_action" ]
  },
  "long_action": {
    "tk_close_action":  "poptknr" 
  }
}

__reducer = __Reducer()
    
#def __init__(self,name,tokens,grammar,associativity,type_manager,reducer,accept_action,options=None):
__generator = HacketGenerator(
    "test",
     tokens = __tokens,
     grammar = __grammar,
     associativity = __associativity,
     rule_assoc = __rule_assoc,
     accept_action = "accept",
     type_manager = SemanticValuesManager(),
     reducer = __reducer,
     tokenizers =  __additional_tokenizers,
     token_actions = __token_actions,
     options = None #options
  )

def get_parser_data(filename,opt_trace=False):
  __reducer.reset()
  parser = __generator.generate()
  accepted, returned = parser.parseFile(filename,opt_trace)
  if not accepted:
    raise ValueError("Grammar loading failed with error:\n  %s"%returned)

  return returned

def get_parser_data_from_string(grammar_text,opt_trace=False):
  __reducer.reset()
  parser = __generator.generate()
  accepted, returned = parser.parseString(grammar_text,opt_trace)
  if not accepted:
    raise ValueError("Grammar loading failed with error:\n  %s"%returned)

  return returned

if __name__ == "__main__":
  opt_trace = False
  print (get_parser_data("sabine/grammars/sqlite.sg",opt_trace))
#  try: 
#    parser = __generator.generate()
#  except ValueError as e:
#    print "ERROR:", e
#    sys.exit(1)
#  opt_trace = False
#  print parser.parseFile("sabine/grammars/sqlite.sg",opt_trace)

