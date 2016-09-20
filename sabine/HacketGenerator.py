from Grammar import Grammar, PDA
from GrammarDescribingVisitor import GrammarDescribingVisitor 
from nfa import NFA
from dfa import DFA
from SemanticValuesManager import SemanticValuesManager
from copy import deepcopy,copy
import NFAlib
import nfa
import sys

class HacketGenerator:
  """
    Hacket generator is a generator that take:
      - list of tokens
      - grammar

    And generate a python object that is able to 
    parse (from string either from file) that grammar.

    Tokens must be specified as a list of:

      [ <TOKEN_LABEL>, <TOKEN_NFA>, <TOKEN_TYPE>  ]

    Grammar must be specified as a list of:

      [ <PRODUCTION>, <FUNCTION_TO_REDUCE> ]
      
  """
  class Ignore:
    def __init__(self):
      pass

  class __TokenData__:
    def __init__(self, label, ttype, conv_func):
      self.label = label
      self.type = ttype
      self.conv_func = conv_func
    def __str__(self):
      return "<%s,%s>"%(self.label,self.type)

  class HacketStream:
    def getc(self):
      return None
    def ungetc(self,ch):
      pass
    def rewind(self):
      pass

  class HacketStringStream(HacketStream):
    def __init__(self,string):
      self.string = copy(string)
      self.pos = 0
      self.string_size = len(string)
    def getc(self):
      if self.pos < self.string_size:
        ret = self.string[self.pos]
        self.pos = self.pos + 1
      else:
        ret = None
      return ret
    def ungetc(self,ch):
      # TODO: should check that ch is a 1 char string (either raise an exception)
      if self.pos > 0:
        self.pos = self.pos - 1

  class HacketFileStream(HacketStream):
    def __init__(self,filename):
      self.file = open(filename)
      self.ungetbuf = None
    def getc(self):
      if self.ungetbuf != None:
        ch = self.ungetbuf
        self.ungetbuf = None
      else:
        ch = self.file.read(1)
        if ch == "":
          ch = None
      return ch
    def ungetc(self,ch):
      # TODO: should check that ch is a 1 char string (either raise an exception)
      self.ungetbuf = ch

  class ParsingLocation:
    def __init__(self):
      self.line = 1
      self.col = 1

    def __str__(self):
      return "line:%d, col:%d"%(self.line,self.col)

    def countChar(self,ch):
      if ch == '\n':
        self.line = self.line + 1
        self.col = 1
      else:
        self.col = self.col + 1

    def copy(self):
      cp = HacketGenerator.ParsingLocation()
      cp.line = self.line
      cp.col = self.col
      return cp

  class HacketParser:
    __SHIFT__   = 0
    __REDUCE__  = 1
    __ACCEPT__  = 2
    __GOTO__    = 3
    __LOOKAHEAD__ = 4
    __STACK__ = 5
    def __init__(self,pda,dfa,type_manager,reducer):
      self.reducer = reducer
      self.token_state_transitions = [ ]
      self.token_accepting_states = [ ]
      for i in range(len(dfa.states)):
        state = { }
        for tr in dfa.states[i].transitions:
          assert(len(dfa.states[i].transitions[tr]) == 1)
          state[tr] = dfa.states[i].transitions[tr].keys()[0]
        dfa_state = dfa.states[i]
        self.token_state_transitions.append(state)
        dfa_state_data = dfa_state.data
        self.token_accepting_states.append([dfa_state.is_accepting,dfa_state_data])
      
      self.syntax_states = [ ]
      for pda_state in pda.states:
        state = { }
        for symb in pda_state.actions:
          assert(len(pda_state.actions[symb]) == 1)
          pda_action = pda_state.actions[symb][0]
          pda_action_name = pda_action.get_action_name()
          is_terminal = symb in pda.terminals
          if symb in pda.terminals:
            kind = self.__LOOKAHEAD__ 
          else:
            kind = self.__STACK__
          if pda_action_name == "shift":
            action = [ kind, self.__SHIFT__, pda_action.dest ]
          elif pda_action_name == "reduce":
            rule_data = pda_action.rule_data
            if rule_data == None:
              rule_data = self.__default_reduce_action__
            action = [ kind, self.__REDUCE__, pda_action.reduced_symb, pda_action.rule_size, rule_data ]
          elif pda_action_name == "goto":
            action = [ kind, self.__GOTO__, pda_action.dest ]
          elif pda_action_name == "accept":
            action = [ kind, self.__ACCEPT__ ]
          else:
            raise AssertionError("Invalid action name: '%s'"%pda_action_name)
          state[symb] = action
        self.syntax_states.append(state)

    def __default_reduce_action__(self,foffo):
      pass

    def __print_input_stack__(self,stack,max_symbols=5):
      if len(stack) < max_symbols:
        print stack
      else:
        print "%d [ ..."%len(stack),
        f = len(stack) - max_symbols 
        for i in range(f,f+max_symbols):
          print " '%s'"%(stack[i]),
        print "]"


    def __next_token__(self,stream,loc):
      state_idx = 0
      buf = ""
      start_loc = loc.copy()
      while True:
        assert(state_idx < len(self.token_state_transitions))
        state = self.token_state_transitions[state_idx]
        ch = stream.getc()
        if ch == None:
          return True, "$end", buf, start_loc, None
        ch_idx = ord(ch) 
        if ch_idx in state:
          state_idx = state[ch_idx]
          buf = buf + ch
          loc.countChar(ch)
        else:
          stream.ungetc(ch)
          acc_couple = self.token_accepting_states[state_idx]
          accepting = acc_couple[0]
          data = acc_couple[1]
          if accepting:
            if data.type == HacketGenerator.Ignore:
              state_idx = 0
              buf = ""
              start_loc = loc.copy()
            else:
              # implement a function call for semathic data
              sem_value = None
              if data.conv_func != None:
                sem_value = data.conv_func(buf)
              return True, data.label,buf,start_loc,sem_value
          else:
            print "Unexpected char at %s: "%loc,ord(ch)
            sys.exit(1)

    def __parse(self,stream,max_iterations=1000,trace_run=True):
      loc = HacketGenerator.ParsingLocation()
      state_stack = [ 0 ]
      input_stack = [  ]
      sem_stack = []
      n_iterations = 0
      acc, lookahead, str, token_loc, sem_value = self.__next_token__(stream,loc)
      while True:
        current_state_idx = state_stack[-1]
        if input_stack:
          symbol_on_stack = input_stack[-1]
        else:
          symbol_on_stack = None
        assert(current_state_idx < len(self.syntax_states))
        current_state = self.syntax_states[current_state_idx]
        if trace_run:
          print "\nstate %d - Lookhaed: '%s'"%(current_state_idx, lookahead)
        if symbol_on_stack in current_state:
          action = current_state[symbol_on_stack]
        elif lookahead in current_state and current_state[lookahead][0] == self.__LOOKAHEAD__:
          action = current_state[lookahead]
        else:
          print "ERROR at %s --> %s <%s>"%(token_loc,str,lookahead)
          sys.exit(1)

        if trace_run:
          print "  state stack : ",state_stack
          print "  sem stack   : ",sem_stack
          print "  symbol stack: ",
          self.__print_input_stack__(input_stack)

        if action[1] == self.__SHIFT__:
          input_stack.append(lookahead)
          sem_stack.append(sem_value)
          state_stack.append(action[2])
          acc, lookahead, str, token_loc,sem_value = self.__next_token__(stream,loc)
          if trace_run:
            print "  shift and go to %d"%state_stack[-1]
        elif action[1] == self.__GOTO__:
          state_stack.append(action[2])
          if trace_run:
            print "  go to %d"%state_stack[-1]
        elif action[1] == self.__REDUCE__:
          n_symb_to_pull = action[3]
          symb_to_push = action[2]
          reduce_data = action[4]

          if trace_run:
            print "  reducing to '%s' and pulling %d"%(symb_to_push,n_symb_to_pull)

          assert(len(input_stack) >= n_symb_to_pull)

          print "BEFORE:",sem_stack
          if reduce_data:
            sem_value = reduce_data(symb_to_push,sem_stack[-n_symb_to_pull:])
          else:
            sem_value = None

          del state_stack[-n_symb_to_pull:]
          del input_stack[-n_symb_to_pull:]
          del sem_stack[-n_symb_to_pull:]
          input_stack.append(symb_to_push)
          sem_stack.append(sem_value)
          print "AFTER:",sem_stack
        elif action[1] == self.__ACCEPT__:
          print "ACCEPTED!!!"
          sys.exit(1)
        else:
          raise AssertionError("Internal incosinstency")

        n_iterations = n_iterations + 1
        if n_iterations > max_iterations:
          break
        

    def parseString(self,string):
      stream = HacketGenerator.HacketStringStream(string)
      self.__parse(stream)

    def parseFile(self,filename):
      stream = HacketGenerator.HacketFileStream(filename)
      self.__parse(stream)


  def __init__(self,name,tokens,grammar,type_manager,reducer):
    print "Generating tokenizer"
    tokenizer, terminals_idx = self.__tokenizer__(tokens,type_manager)
    print "Generating push-down automata"

    for p in grammar:
      if len(p) == 3:
        red_func_name = p[2]
        if red_func_name not in dir(reducer):
          raise ValueError("Action for reduce rele '%s' is not a method fo reducer object"%(p))
        red_func = getattr(reducer, red_func_name)
        if not callable(red_func):
          raise ValueError("Action for reduce rele '%s' is not a callable member in reducer object"%(p))
        p[2] = red_func

    pda = self.__pda__(name,grammar)
           
    for symb in pda.terminals:
      if symb not in terminals_idx and Grammar.AUGMENT_END_LABEL != symb:
        raise ValueError("Symbol '%s' is a terminal in grammar but is not defined as token"%symb)

    self.pda = pda
    self.nfa = tokenizer
    self.type_manager = type_manager
    self.reducer = reducer

    self.pda.describe()

  def generate(self):
    return self.HacketParser(self.pda,self.nfa,self.type_manager,self.reducer)

  def __pda__(self,name,productions):
    grammar = Grammar(name,productions)
    grammar.describe()
    pda = PDA(grammar,trace_creation=False)
    return pda

  def __check_valid_token_type__(self,ttype):
    return True
   
  def __tokenizer__(self,tokens,type_manager):
    if type(tokens) != type([]):
      raise TypeError("Tokens must be a list")
    lst = [ ]
    terminal_idx = {}
    for token in tokens:
      if type(token) != type([]):
        raise TypeError("Each single Token must be a list")
      if len(token) != 3:
        raise ValueError("Each token must be formed as [<TOKEN_LABEL>, <TOKEN_NFA>, <TOKEN_TYPE>]")
      label = token[0]
      nfa = token[1]
      ttype = token[2]
      conv_fun = type_manager.get_converter_function(ttype)

      if type(label) != type(""):
        raise ValueError("Token label must be a string")

      if not isinstance(nfa,NFA):
        raise ValueError("Token nfa must be an NFA (is a '%s')"%nfa)

      if not self.__check_valid_token_type__(ttype):
        raise ValueError("Token type '%s' is not known"%ttype)

      if conv_fun == None and ttype != None and ttype != HacketGenerator.Ignore:
        raise ValueError("Token '%s' has unknown type '%s'"%(label,ttype))

      if label[0] == "$":
        raise ValueError("Token '%s' is starting with '$', this is not allowed")

      terminal_idx[label] = "YES"

      token_data = self.__TokenData__(label = label, ttype = ttype, conv_func = conv_fun)
      lst.append(NFA.clone(nfa,token_data))
    nfa = NFA.alternative(lst)
    dfa = DFA(nfa)
    return dfa, terminal_idx


def generate_hacket_parser():
  """
  this function will use the HacketGenerator to generate
  a parser to parse gramatics (from file either string) to be feeded to 
  to the HacketGenerator (instead of describing them via python struts).

  """

  class Reducer:
    def __init__(self):
      pass

    def reduce_prod_def(self,symbol,values):
      assert(len(values) == 4 or len(value) == 5)
      print "Reducing symbol: '%s' <- "%symbol,
      for v in values:
        print " '%s'"%(v),
      print ""

    def reduce_print(self,symbol,values):
      print "PRINT<<%s>>"%values[1]
      return "printed_%s"%values[1]

    def reduce_prod_el(self,symbol,values):
      assert(len(values) == 1)
      print "OO Reducing prod element: '%s'\n"%values[0]

    def reduce(self,symbol,values):
      pass
    
#  generator = HacketGenerator(
#      "test",
#      tokens = [
#          ["ident",       NFAlib.c_identifier(),    "string"],
#          ["|",           NFA.i("|"),               None ],
#          [";",           NFA.i(";"),               None ],
#          [":",           NFA.i(":"),               None ],
#          ["'",           NFA.i("'"),               None ],
#          ["tk_token",    NFA.s("%token"),          None ],
#          ["blanks",      NFA.plus(NFAlib.space()), HacketGenerator.Ignore ],
#          ["char_const",  NFAlib.char_const(),      "char_const" ]
#        ],
#      grammar = [
#          [ "input",                [ "element" ], "reduce"],
#          [ "input",                [ "element" , "input" ], "reduce" ],
#          [ "element",              [ "token_def" ] ],
#          [ "element",              [ "production_def" ] , "reduce"],
#          [ "token_def",            [ "tk_token", "ident" ], "reduce" ],
#          [ "production_def",       [ "ident", ":", "prod", "other_productions", ";" ], "reduce_prod_def" ],
#          [ "production_def",       [ "ident", ":", "prod", ";" ], "reduce_prod_def"],
#          [ "other_productions",    [ "|", "prod" ], "reduce"],
#          [ "other_productions",    [ "|", "prod", "other_productions"], "reduce"],
#
#          [ "prod",                 [ "prod_el", "prod" ], "reduce"],
#          [ "prod",                 [ "prod_el" ], "reduce"],
#
#          [ "prod_el",              [ "ident" ], "reduce_prod_el"],
#          [ "prod_el",              [ "char_const" ], "reduce_prod_el"]
#         ],
#       type_manager = SemanticValuesManager(),
#       reducer = Reducer()
#    )

  generator = HacketGenerator(
      "test",
      tokens = [ 
        [ "tk_print", NFA.s("print"), "string" ],
        [ "VAR",      NFAlib.c_identifier(), "string" ],
        [ ";",        NFA.i(";"),  "string"],
        [ "blanks",   NFA.plus(NFAlib.space()), HacketGenerator.Ignore ]
      ],
      grammar = [
        [ "statement", [ "tk_print", "VAR", ";" ], "reduce_print" ],
        [ "statement", [ "statement", "tk_print", "VAR", ";" ], "reduce_print" ]
      ],
      type_manager = SemanticValuesManager(),
      reducer = Reducer()
    )
  return generator.generate()


if __name__ == "__main__":
  parser = generate_hacket_parser()
#parser.parseFile("sabine/grammars/SabineMetaGrammar.sg")
#  parser.parseFile("sabine/grammars/InfixCalculator.sg")
  parser.parseString("print var; print gianni; okkk")

