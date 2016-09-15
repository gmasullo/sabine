from Grammar import Grammar
from Grammar import PDA
from nfa import NFA
import nfa
import sys
from dfa import DFA
from copy import copy
from copy import deepcopy
import NFAlib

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
    def __init__(self, label, ttype):
      self.label = label
      self.type = ttype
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
    def __init__(self,pda,dfa):
      self.token_state_transitions = [ ]
      self.token_accepting_states = [ ]
      for i in range(len(dfa.states)):
        state = { }
        for tr in dfa.states[i].transitions:
          assert(len(dfa.states[i].transitions[tr]) == 1)
          state[tr] = dfa.states[i].transitions[tr].keys()[0]
        dfa_state = dfa.states[i]
        self.token_state_transitions.append(state)
        self.token_accepting_states.append([dfa_state.is_accepting,dfa_state.data])


    def __next_token__(self,stream,loc):
      state_idx = 0
      buf = ""
      start_loc = loc.copy()
      while True:
        assert(state_idx < len(self.token_state_transitions))
        state = self.token_state_transitions[state_idx]
        ch = stream.getc()
        if ch == None:
          return True, "$end", buf, start_loc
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
              return True, data.label,buf, start_loc
          else:
            print "Unexpected char at %s: "%loc,ord(ch)
            sys.exit(1)

    def __parse__(self,stream):
      loc = HacketGenerator.ParsingLocation()
      cnt = 0
      while True:
        acc, label, str, token_loc = self.__next_token__(stream,loc)
        if label == "$end":
          break
        print "@at %s -->"%token_loc,acc,label
        cnt = cnt + 1
        if cnt > 10000:
          break
        

    def parseString(self,string):
      stream = HacketStringStrem(string)
      self.__parse__(stream)

    def parseFile(self,filename):
      stream = HacketGenerator.HacketFileStream(filename)
      self.__parse__(stream)


  def __init__(self,name,tokens,grammar):
    print "Generating tokenizer"
    tokenizer, terminals_idx = self.__tokenizer__(tokens)
    print "Generating push-down automata"
    pda = self.__pda__(name,grammar)

    for symb in pda.terminals:
      if symb not in terminals_idx and Grammar.AUGMENT_END_LABEL != symb:
        raise ValueError("Symbol '%s' is a terminal in grammar but is not defined as token"%symb)

    if False:
      for state_idx in range(len(dfa.states)):
        state = dfa.states[state_idx]
        for input in state.transitions:
          print "--->",input
    self.pda = pda
    self.nfa = tokenizer

  def generate(self):
    return self.HacketParser(self.pda,self.nfa)

  def __pda__(self,name,productions):
    grammar = Grammar(name,productions)
    pda = PDA(grammar,trace_creation=False)
    return pda

  def __check_valid_token_type__(self,ttype):
    return True
   
  def __tokenizer__(self,tokens):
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



      if type(label) != type(""):
        raise ValueError("Token label must be a string")

      if not isinstance(nfa,NFA):
        raise ValueError("Token nfa must be an NFA (is a '%s')"%nfa)

      if not self.__check_valid_token_type__(ttype):
        raise ValueError("Token type '%s' is not known"%ttype)

      if label[0] == "$":
        raise ValueError("Token '%s' is starting with '$', this is not allowed")

      terminal_idx[label] = "YES"

      token_data = self.__TokenData__(label = label, ttype = ttype)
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
    
  generator = HacketGenerator(
      "test",
      tokens = [
          ["ident",     NFAlib.c_identifier(),    "string"],
          ["|",         NFA.i("|"),               None ],
          [";",         NFA.i(";"),               None ],
          [":",         NFA.i(":"),               None ],
          ["'",         NFA.i("'"),               None ],
          ["tk_token",  NFA.s("%token"),          None ],
          ["blanks",    NFA.plus(NFAlib.space()), HacketGenerator.Ignore ]
        ],
      grammar = [
          [ "input",                [ "element" ] ],
          [ "input",                [ "element" , "input" ] ],
          [ "element",              [ "token_def" ] ],
          [ "element",              [ "production_def" ] ],
          [ "token_def",            [ "tk_token", "ident" ] ],
          [ "production_def",       [ "ident", ":", "prod", "other_productions", ";" ] ],
          [ "production_def",       [ "ident", ":", "prod", ";" ]],
          [ "other_productions" ,   [ "|", "prod" ]],
          [ "other_productions" ,   [ "|", "prod", "other_productions"]],
          [ "prod" ,                [ "ident" ]],
          [ "prod" ,                [ "ident", "prod" ]]
         ]
    )



  return generator.generate()


if __name__ == "__main__":
  parser = generate_hacket_parser()
  parser.parseFile("sabine/grammars/SabineMetaGrammar.sg")
    


