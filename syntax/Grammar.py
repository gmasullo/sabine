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
    def __init__(self,owner,name):
      if type(name) != type(""):
        raise TypeError("name must be a string")
      self.name = name
      self.productions = [ ]
      self.owner = owner
      self.first_set = None

    def reset_first_set(self):
      self.first_set = None

    def get_first_set(self,visited={}):
      if self.first_set != None and not self.owner.must_recalculate_first_set():
        return self.first_set

    def calculate_first_set(self):
      first_set = []
      for rule in self.productions:
        assert(len(rule.RH) > 0)
        s = self.owner.get_first_set(rule.RH[0])
        first_set.extend(s)
      self.first_set = first_set
      return first_set
        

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
    self.terminals = { }
    self.productions = [  ]
    self.number_of_calculated_first_set = 0

    for prod in productions:
      self.add_production(prod)

    
    self.__recalculate_all_first_sets()

  def __recalculate_all_first_sets(self):
    for symb_name in self.nonterminals:
      self.nonterminals.calculate_first_set()

  def __scan_production__(self,prod):
    if prod.LH in self.terminals:
      del self.terminals[prod.LH]

    for term in prod.RH:
      if not term in self.nonterminals and not term in self.terminals:
        self.terminals[term] = "YES"

  def is_terminal(self,t):
    if t in self.terminals:
      return True
    return False

  def get_follow_set(self,t,visited={}):
    if type(t) != type(""):
      raise TypeError("Symbol must be a string (it is '%s')"%t)
    if t in self.terminals:
      return [ t ]
    if t in visited:
      return []
    if t not in self.nonterminals:
      raise ValueError("'%s' is not a grammar symbol"%t)
    visited[t] = "YES"
    nonterm = self.nonterminals[t]
    return nonterm.get_first_set(visited)

    
  def get_first_set(self,t,visited={}):
    if type(t) != type(""):
      raise TypeError("Symbol must be a string (it is '%s')"%t)
    if t in self.terminals:
      return [ t ]
    if t in visited:
      return []
    if t not in self.nonterminals:
      raise ValueError("'%s' is not a grammar symbol"%t)
    visited[t] = "YES"
    nonterm = self.nonterminals[t]
    return nonterm.get_first_set(visited)

      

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
      nonterm = self.__NonTerminal__(self,LH)
      self.nonterminals[LH] = nonterm

    nonterm.append(prod)

    self.__scan_production__(prod)

  def describe(self):
    cnt = 1
    for nonterm_name in self.nonterminals:
      nonterm = self.nonterminals[nonterm_name]
      print "Symbol: ",cnt
      nonterm.describe()
      cnt = cnt + 1
    

 
