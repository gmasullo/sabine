from __future__ import print_function
import sabine.NFAlib as NFAlib,sabine.nfa,sys,inspect

from sabine.GrammarDescribingVisitor import GrammarDescribingVisitor 
from sabine.Grammar import Grammar, PDA
from sabine.nfa import NFA
from sabine.dfa import DFA
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.Ignore import Ignore,MoreInput,ActionLiteral,Action
from copy import deepcopy,copy


def get_number_of_args(func):
  return len(inspect.getfullargspec(func).args)


class TokenizerPusher:
  def __init__(self,reducer,tokenizer_to_be_pushed):
    self.reducer = reducer
    self.tokenizer_to_be_pushed = tokenizer_to_be_pushed

  #def __call__(self,values):
  #  self.reducer.push(tokenizer_to_be_pushed)

class Tokenizer:
  def __init__(self,dfa_data):
    assert("matches" in dfa_data)
    dfa = dfa_data["matches"]
    if "actions" in dfa_data:
      token_actions = dfa_data["actions"]
    else:
      token_actions = { }
    self.token_state_transitions = [ ]
    self.token_accepting_states = [ ]
    self.token_actions = token_actions
    for i in range(len(dfa.states)):
      state = { }
      for tr in dfa.states[i].transitions:
        assert(len(dfa.states[i].transitions[tr]) == 1)
        state[tr] = list(dfa.states[i].transitions[tr].keys())[0]
      dfa_state = dfa.states[i]
      self.token_state_transitions.append(state)
      dfa_state_data = dfa_state.data
      self.token_accepting_states.append([dfa_state.is_accepting,dfa_state_data])
    self.reset_buffer = True
    self.buf = ""

  def next_token(self,stream,loc):
    state_idx = 0
    if self.reset_buffer:
      self.buf = ""
    self.reset_buffer = True
    start_loc = loc.copy()
    if stream.eof():
      return True, "$end", self.buf, start_loc, None

    while True:
      assert(state_idx < len(self.token_state_transitions))
      state = self.token_state_transitions[state_idx]
      ch = stream.getc()
      if ch != None:
        ch_idx = ord(ch) 
      else:
        if state_idx == 0:
          return True, "$end", self.buf, start_loc, None
        ch_idx = -1
      if ch_idx in state:
        state_idx = state[ch_idx]
        self.buf = self.buf + ch
        loc.countChar(ch)
      else:
        if ch != None:
          stream.ungetc(ch)
        acc_couple = self.token_accepting_states[state_idx]
        accepting = acc_couple[0]
        data = acc_couple[1]
        if accepting:
            return True, data.label,self.buf,start_loc,data
        else:
          error_text =  "Unexpected char at %s: '%s' (read so far '%s')"%(loc,ch,self.buf)
          return False, error_text, self.buf,loc, None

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

  ASSOC_RITE = Grammar.ASSOC_RITE
  ASSOC_LEFT = Grammar.ASSOC_LEFT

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
    def eof(self):
      return False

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
    def eof(self):
      return self.pos >= self.string_size

  class HacketFileStream(HacketStream):
    def __init__(self,filename):
      self.file = open(filename)
      self.ungetbuf = None
      self.eof_reached = False
    def getc(self):
      if self.ungetbuf != None:
        ch = self.ungetbuf
        self.ungetbuf = None
      else:
        ch = self.file.read(1)
        if ch == None:
           self.eof_reached = True
        if ch == "":
          ch = None
      return ch
    def ungetc(self,ch):
      # TODO: should check that ch is a 1 char string (either raise an exception)
      self.ungetbuf = ch
    def eof(self):
      return self.eof_reached

  class ParsingLocation:
    def __init__(self,input_filename):  #= None):
      self.filename = input_filename
      self.start_line = 1
      self.start_col = 1
      self.line = 1
      self.col = 1

    def __str__(self):
      if self.start_line == self.line:
        return "line:%d, col:%d"%(self.line,self.col)
      else:
        return "[l:%d,c:%d -> l:%d,c:%d]"%(self.start_line,self.start_col,
            self.line,self.col)

    def countChar(self,ch):
      if ch == '\n':
        self.line = self.line + 1
        self.col = 1
      else:
        self.col = self.col + 1

    def copy(self):
      cp = HacketGenerator.ParsingLocation(self.filename)
      cp.line = self.line
      cp.col = self.col
      cp.start_line = self.line
      cp.start_col = self.col
      return cp

    @classmethod
    def group(cls,first,last):
      assert(first.filename == last.filename)
      cp = HacketGenerator.ParsingLocation(first.filename)
      cp.line = last.line
      cp.col = last.col
      cp.start_line = first.line
      cp.start_col = first.col
      return cp

  class HacketParser:
    __SHIFT__   = 0
    __REDUCE= 1
    __ACCEPT = 2
    __GOTO = 3
    __LOOKAHEAD__ = 4
    __STACK__ = 5

    def __get_tokenizer_actions(self,tknzr_name,token_actions):
      assert("$default" in token_actions)
      if tknzr_name in token_actions:
        assert(type(token_actions[tknzr_name]) == type({}))
        return token_actions[tknzr_name]
      return {}

    def __init__(self,pda,dfa,type_manager,reducer,token_actions,accept_func=None,tokenizers=None):
      self.reducer = reducer
      self.accept_func = accept_func
      self.symb_descr = pda.symb_descr
      self.tokenizer = Tokenizer({ "matches": dfa, "actions": self.__get_tokenizer_actions("$default",token_actions)})
      self.tokenizers = {}

      if tokenizers != None:
        for ddfa in tokenizers:
          self.tokenizers[ddfa] = Tokenizer({"matches":tokenizers[ddfa],"actions":self.__get_tokenizer_actions(ddfa,token_actions)})

      self.tokenizers_stack = []
      
      self.syntax_states = [ ]
      self.default_reduces = [ ]
      self.state_actions = { }
      for pda_state in pda.states:
        state = { }

        # state actions
        state_callable = None
        if len(pda_state.data_lst) > 0:
          state_callable = pda_state.data_lst[0]
          if len(pda_state.data_lst) > 1:
            print ("Warning: state %d has more than one action, using only the first")

        if state_callable != None:
          pos = state_callable[0]
          action = state_callable[1]
          if type(action) == type(""): #  if the action is a string, it must be a function member of reducer
            if action not in dir(self.reducer):
              raise ValueError("State action '%s' is not in reducer"%action)
            action_func = getattr(self.reducer,action)
            if not callable(action_func):
              raise ValueError("Accept action '%s' is not a function of reducer"%action)
            self.state_actions[pda_state.idx] = [ pos, action_func ]
          else:
            raise ValueError("Action '%s' is not handled"%action)
        #########################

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
            action = [ kind, self.__REDUCE, pda_action.reduced_symb, pda_action.rule_size, rule_data, pda_action.rule ]
          elif pda_action_name == "goto":
            action = [ kind, self.__GOTO, pda_action.dest ]
          elif pda_action_name == "accept":
            action = [ kind, self.__ACCEPT ]
          else:
            raise AssertionError("Invalid action name: '%s'"%pda_action_name)
          state[symb] = action
        self.syntax_states.append(state)
        if pda_state.default != None:
          action = [ None, self.__REDUCE, 
            pda_state.default.reduced_symb,
            pda_state.default.rule_size,
            pda_state.default.rule_data,
            pda_state.default.rule ]
        else:
          action = None
        self.default_reduces.append(action)

    def __default_reduce_action__(self,symb,values):
      if len(values) > 0:
        return values[0]
      return None

    def __print_input_stack__(self,stack,max_symbols=5):
      if len(stack) <= max_symbols:
        if self.symb_descr != None:
          print ("[ ",end='')
          for el in stack:
            if el in self.symb_descr:
              print ("%s "%self.symb_descr[el],end='')
            else:
              print ("%s "%el,end='')
          print ("]")
        else:
          print (stack)
      else:
        print ("%d [ ..."%len(stack),end='')
        f = len(stack) - max_symbols 
        for i in range(f,f+max_symbols):
          s = stack[i]
          if self.symb_descr and s in self.symb_descr:
            s = self.symb_descr[s]
          print (" '%s'"%(s),end='')
        print ("]")

    def __print_trace_info(self,state_stack,sem_stack,input_stack):
      print ("  state stack : ",state_stack)
      print ("  sem stack   : ",sem_stack)
      print ("  symbol stack: ",end='')
      self.__print_input_stack__(input_stack)


    def __next_token(self,stream,loc):
      done = False
      sem_value = None
      while not done:
        acc, lookahead, str, token_loc, value_data = self.tokenizer.next_token(stream,loc)
        done = True
        if value_data != None:
          if value_data.type == Ignore:
            done = False
          if value_data.type == MoreInput:
            done = False
            self.tokenizer.reset_buffer = False
          if value_data.conv_func != None:
            sem_value = value_data.conv_func(str)
          if lookahead in self.tokenizer.token_actions:
            action = self.tokenizer.token_actions[lookahead]
            self.__handle_token_action(lookahead,action)
      return acc, lookahead, str, token_loc, sem_value

    def __parse(self,stream,input_filename, max_iterations=10000,trace_run=False):
      loc = HacketGenerator.ParsingLocation(input_filename)
      state_stack = [ 0 ]
      input_stack = [  ]
      sem_stack = []
      loc_stack = []
      n_iterations = 0
      acc, lookahead, str, token_loc, sem_value = self.__next_token(stream,loc)

      if not acc:
        return False, lookahead
      while True:
        current_state_idx = state_stack[-1]
        assert(current_state_idx < len(self.syntax_states))

        current_state = self.syntax_states[current_state_idx]

        # state action
        if current_state_idx in self.state_actions:
          couple = self.state_actions[current_state_idx]
          pos = couple[0] 
          func = couple[1]
          assert(pos <= len(sem_stack))
          if callable(func):
            sem = func(sem_stack[-pos:])

        if trace_run:
          print ("\nstate %d - Lookhaed: '%s' at %s"%(current_state_idx, lookahead,token_loc))
          self.__print_trace_info(state_stack,sem_stack,input_stack)

        # determine the action given state and lookahead
        if lookahead in current_state and current_state[lookahead][0] == self.__LOOKAHEAD__:
          action = current_state[lookahead]
        else:
          if self.default_reduces[current_state_idx]:
            action = self.default_reduces[current_state_idx]
          else:
            if lookahead == "$end":
              error_text = "Unexpected end of input seen"
            else:
              error_text = "Unexpected '%s' (%s) at %s"%(str,lookahead,token_loc)
            return False, error_text


        assert(action[1] != self.__GOTO)

        if action[1] == self.__SHIFT__:
          input_stack.append(lookahead)
          sem_stack.append(sem_value)
          loc_stack.append(token_loc)
          state_stack.append(action[2])
          acc, lookahead, str, token_loc,sem_value = self.__next_token(stream,loc)
          if not acc:
            return False, lookahead
          if trace_run:
            print ("  shift and go to %d"%state_stack[-1])
        elif action[1] == self.__REDUCE:
          n_symb_to_pull = action[3]
          symb_to_push = action[2]
          reduce_data = action[4]

          if trace_run:
            print ("  reducing to '%s' and pulling %d (rule %d)"%(symb_to_push,n_symb_to_pull,action[5]),end='')

          assert(len(input_stack) >= n_symb_to_pull)

          if reduce_data != None:
            if n_symb_to_pull > 0:
              if get_number_of_args(reduce_data) == 3:
                sem = reduce_data(symb_to_push,sem_stack[-n_symb_to_pull:])
              else:
                sem = reduce_data(symb_to_push,sem_stack[-n_symb_to_pull:],loc_stack[-n_symb_to_pull:])
            else:
              if get_number_of_args(reduce_data) == 4:
                sem = reduce_data(symb_to_push,[])
              else:
                sem = reduce_data(symb_to_push,[],[])
          else:
            sem = self.__default_reduce_action__(symb_to_push,sem_stack[-n_symb_to_pull:])

          sloc = HacketGenerator.ParsingLocation.group(loc_stack[-n_symb_to_pull],loc_stack[-1])

          if n_symb_to_pull > 0:
            del state_stack[-n_symb_to_pull:]
            del input_stack[-n_symb_to_pull:]
            del sem_stack[-n_symb_to_pull:]
            del loc_stack[-n_symb_to_pull:]
          input_stack.append(symb_to_push)
          sem_stack.append(sem)
          loc_stack.append(sloc)

          current_state_idx = state_stack[-1]
          assert(current_state_idx < len(self.syntax_states))
          current_state = self.syntax_states[current_state_idx]
          
          if symb_to_push in current_state:
            action = current_state[symb_to_push]
            assert(action[1] == self.__GOTO)
            state_stack.append(action[2])
            if trace_run:
              print ("  go to %d"%state_stack[-1])
              self.__print_trace_info(state_stack,sem_stack,input_stack)

        elif action[1] == self.__ACCEPT :
          value = None
          if self.accept_func != None:
            value = self.accept_func(sem_stack[0])
          return True, value 
        else:
          raise AssertionError("Internal incosinstency")

        n_iterations = n_iterations + 1
        if n_iterations > max_iterations:
          print ("Reached max iterations")
          break

    def __handle_token_action(self,token,action):
      if type(action) == type(""):
        cmd = action
        arg = ""
      else:
        cmd = action[0]
        arg = action[1]
      if cmd == "pushtknr":
        if arg not in self.tokenizers:
          raise ValueError("Tokenizer '%s' not defined"%arg)
        self.tokenizers_stack.append(self.tokenizer)
        self.tokenizer = self.tokenizers[arg]
      elif cmd == "poptknr":
        assert(len(self.tokenizers_stack) != 0)
        tknr = self.tokenizers_stack.pop()
        self.tokenizer = tknr
      else:
        raise ValueError("Tokenizer action '%s' underfined"%cmd)




    def parseString(self,string,trace_parsing=False,max_iterations=100000):
      stream = HacketGenerator.HacketStringStream(string)
      return self.__parse(stream,"<string>",trace_run=trace_parsing,max_iterations=max_iterations)

    def parseFile(self,filename,trace_parsing=False,max_iterations=100000):
      stream = HacketGenerator.HacketFileStream(filename)
      return self.__parse(stream,filename,trace_run=trace_parsing,max_iterations=max_iterations)


  def __get_options(self,name,options,def_value):
    if options != None and name in options:
      return  options[name]
    else:
      return def_value


  def __handle_options(self,options):
    self.verbose = self.__get_options("verbose",options,False)

  @classmethod
  def fromDict(cls,dict_data,reducer,type_manager,options=None):
    if "tokenizers" in dict_data:
      tokenizers = dict_data["tokenizers"]
    else:
      tokenziers = {}
    return HacketGenerator(
        dict_data["name"],
        dict_data["tokens"],
        dict_data["grammar"],
        dict_data["symb_precedence"],
        dict_data["rule_precedence"],
        type_manager,
        reducer,
        accept_action = dict_data["accept_action"],
        symb_descr = dict_data["symb_descr"],
        token_actions = dict_data["token_actions"],
        tokenizers=tokenizers,
        options = options)

  def __init__(self,name,tokens,grammar,associativity,rule_assoc,type_manager,reducer,accept_action,symb_descr=None,token_actions=None,tokenizers=None,options=None):
    self.__handle_options(options)

    if token_actions == None:
      token_actions = { "$default": {} }

    if tokenizers == None:
      tokenizers = {}

    if len(grammar) == 0:
      raise ValueError("Grammar is empty")

    if len(tokens) == 0:
      raise ValueError("Token list is empty")

    tokenizer, terminals_idx = self.__tokenizer(tokens,type_manager)
    self.tokenizers = {}

    for tknzr_name in tokenizers:
      tokens = tokenizers[tknzr_name]
      tknzr, idx = self.__tokenizer(tokens,type_manager)
      self.tokenizers[tknzr_name] = tknzr
      terminals_idx.update(idx)

    self.token_actions = token_actions

    if accept_action != None:
      if accept_action not in dir(reducer):
         raise ValueError("Accept action '%s' is not in reducer"%accept_action)
      accept_action_func = getattr(reducer,accept_action)
      if not callable(accept_action_func):
        raise ValueError("Accept action '%s' is not a function of reducer"%accept_action)
    else:
      accept_action_func = None

    for p in grammar:
      if len(p) == 3:
        red_func_name = p[2]
        if type(red_func_name) != type(""):
           raise ValueError("HacketGenerator only handle 'function call' actions (received instead '%s')"%red_func_name)
        if red_func_name not in dir(reducer):
          raise ValueError("Action to reduce rule '%s' is not a method of reducer object"%(p))
        red_func = getattr(reducer, red_func_name)
        if not callable(red_func):
          raise ValueError("Action to reduce rule '%s' is not a callable member in reducer object"%(p))
        p[2] = red_func

    pda = self.__pda(name,grammar,associativity,rule_assoc,symb_descr,self.verbose)
    
    for symb in pda.terminals:
      if symb not in terminals_idx and Grammar.AUGMENT_END_LABEL != symb:
        raise ValueError("Symbol '%s' is a terminal in grammar but is not defined as token"%symb)

    self.pda = pda
    self.nfa = tokenizer
    self.type_manager = type_manager
    self.reducer = reducer
    self.accept_action = accept_action_func

  def generate(self):
    return self.HacketParser(self.pda,self.nfa,self.type_manager,self.reducer,self.token_actions,self.accept_action,self.tokenizers)

  def __pda(self,name,productions,associativity,rule_assoc,symb_descr,describe=False):
    grammar = Grammar(name,productions,associativity,rule_assoc,symb_descr=symb_descr)
    pda = PDA(grammar,trace_creation=describe)

    if len(pda.conflicts) > 0:
      print ("Grammar has %d conflicts:"%len(pda.conflicts))
      for confl in pda.conflicts:
        print (" - %s"%confl)
        confl.state.describe(True)
        print ("\n\n")

    if describe:
      grammar.describe()
      pda.describe()
    return pda

  def __check_valid_token_type__(self,ttype):
    return True
   
  def __tokenizer(self,tokens,type_manager):
    if type(tokens) != type([]):
      raise TypeError("Tokens must be a list")
    lst = [ ]
    terminal_idx = {}
    for token in tokens:
      if type(token) != type([]):
        raise TypeError("Each single Token must be a list")
      if len(token) != 3:
        raise ValueError("Each token must be formed as [<TOKEN_LABEL>, <TOKEN_NFA>, <TOKEN_TYPE>] instead is '%s'"%(token))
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

      if conv_fun == None and ttype != None and ttype != Ignore and ttype != MoreInput:
        raise ValueError("Token '%s' has unknown type '%s'"%(label,ttype))

      if label[0] == "$":
        raise ValueError("Token '%s' is starting with '$', this is not allowed")

      terminal_idx[label] = "YES"

      token_data = self.__TokenData__(label = label, ttype = ttype, conv_func = conv_fun)
      lst.append(NFA.clone(nfa,token_data))
    nfa = NFA.alternative(lst)
    dfa = DFA(nfa)
    return dfa, terminal_idx


def generate_hacket_parser(options=None):
  """
  this function will use the HacketGenerator to generate
  a parser to parse gramatics (from file either string) to be feeded to 
  to the HacketGenerator (instead of describing them via python struts).

  """

  class Reducer:
    def __init__(self):
      productions = [ ]

    def accept(self,value):
      print ("Accepted: ",value)

    def __append_symb_prod(self,lst):
      LH = lst[0]
      assert(type(LH)==type(""))
      for idx in range(1,len(lst)-1):
        print ("     ",lst[idx])

    def reduce_input(self,symbol,values):
      if len(values) == 1:
        print ("--->",values[0])
      elif len(values) == 2:
        print ("--->",values[1])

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
      print ("REDUCING (%s) from "%(symbol),values)
      return values[0]
    
  generator = HacketGenerator(
      "test",
      accept_action = "accept",
      tokens = [
          ["ident",         NFAlib.c_identifier(),    "string"],
          ["tk_token",      NFA.s("%token"),          None ],
          ["tk_tokenizer",  NFA.s("%tokenizer"),          None ],
          ["blanks",        NFA.plus(NFAlib.space()), Ignore ],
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
        ],
      grammar = [
          [ "input",                [ "input_element"  ],                               "reduce_input" ],
          [ "input",                [ "input",  "input_element" ],                      "reduce_input" ],

          [ "input_element",        [ "production_def" ],                               "reduce_same" ],
          [ "input_element",        [ "token_def" ],                                    "reduce_same" ],
          [ "input_element",        [ "tokenizer_definition" ] ]

          # rules for additional tokenizer
          [ "tokenizer_definition", [ "tk_tokenizer", "ident", "{", "token_def_list", "}" ] ],
          [ "token_def_list",       [ "token_def_list", "token_def_list" ]],
          [ "token_def_list",       [ "token_def_list" ]],

          # rules for productions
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
         ],
       type_manager = SemanticValuesManager(),
       reducer = Reducer(),
       options = options
    )

  return generator.generate()


if __name__ == "__main__":
  try: 
    parser = generate_hacket_parser()

  except ValueError as e:
    print ("ERROR:", e)
    sys.exit(1)
  parser.parseString("""
 terza := "hello"
 lallo : fuffo  prima
      | rallo  seconda
      | rallo_3 terza
      ; 
 fanno : rico_1 rico_1 ;
""",False);

