"""
  Grammar.py is a module to model a grammar.


  Productions must passed in the construction as an array of them:

  [
    production_1,
    production_2,
    ...
    production_n
  ]

  Each production is in turn an arry as follow:


  [ LEFT_TERM, [ RIGHT_TERM_1, RIGHT_TERM_2,....,RIGHT_TERM_3 ] ]


  Production can be added later in the same form.

  Each term must be a string.

"""
from copy import deepcopy

class Grammar:
  class __Production__:
    def __init__(self,LH,RH):
      if type(LH) != type(""):
        raise TypeError("Left-hand production is malformed '%s'"%RH)
      if type(RH) != type([]):
        raise TypeError("Right-hand production is malformed '%s'"%RH)
      self.LH = LH
      self.RH = RH

    def RH_as_string(self):
      ret = ""
      for term in self.RH:
        if ret == "":
          ret = term
        else:
          ret = ret + " " + term
      return ret

  class __NonTerminal__:
    def __init__(self,name):
      if type(name) != type(""):
        raise TypeError("name must be a string")
      self.name = name
      self.productions = [ ]

    def append(self,production):
      #TODO: check that this is actually an 
      #      instance of __Production__
      self.productions.append(production)
    
    def describe(self):
      assert(len(self.productions) > 0)
      print "%s : %s"%(self.name,self.productions[0].RH_as_string())
      for idx in range(1,len(self.productions)):
        print "  | %s"%self.productions[idx].RH_as_string()
      print "  ;"

  def __init__(self,productions):
    if type(productions) != type([]):
      raise TypeError("Passed productions is not an array")

    self.nonterminals = { }
    self.productions = [  ]

    for prod in productions:
      self.add_production(prod)

  def add_production(self,prod):
    if type(prod) != type([]) or len(prod) != 2 or\
       type(prod[1]) != type([]) or type(prod[0]) != type(""):
      raise TypeError("Production is not wellformed: %s"%prod)

    LH = prod[0]
    RH = prod[1]

    prod = self.__Production__(LH,RH)
    self.productions.append(prod)

    if self.nonterminals.has_key(LH):
      nonterm = self.nonterminals[LH]
    else:
      nonterm = self.__NonTerminal__(LH)
      self.nonterminals[LH] = nonterm

    nonterm.append(prod)

  def describe(self):
    for nonterm_name in self.nonterminals:
      nonterm = self.nonterminals[nonterm_name]
      nonterm.describe()
    

 
