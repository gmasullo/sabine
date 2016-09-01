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
import sys

class Grammar:
  class Item:
    def __init__(self,prod,pos):
      if pos > len(prod.RH):
        raise ValueError("Pos is too high %d, max is %d"%(pos,len(prod.RH)))
      self.prod = prod
      self.pos = pos

    def __str__(self):
      ret = self.prod.LH + " <="
      for i in range(len(self.prod.RH)):
        if i == self.pos:
          ret = ret + " ."
        ret = ret + " " + self.prod.RH[i]
      if self.pos == len(self.prod.RH):
        ret = ret + "."
      return ret

    def advance(self):
      if self.pos >= len(self.prod.RH):
        return None
      return Item(self.prod,self.pos + 1)

    def return_new_symbol(self):
      if self.pos >= len(self.prod.RH):
        return None
      return self.prod.RH[self.pos]



  class Production:
    def __init__(self,idx,LH,RH):
      if type(LH) != type(""):
        raise TypeError("Left-hand production is malformed '%s'"%RH)
      if type(RH) != type([]):
        raise TypeError("Right-hand production is malformed '%s'"%RH)
      self.LH = LH
      self.RH = RH
      self.idx = idx

    def __str__(self):
      ret = "[%02d] " % self.idx +  self.LH + " :="
      for s in self.RH:
        ret = ret + " " + s
      return ret

  class Symbol:
    def __init__(self,name):
      # rules in which the symbol appears in LH
      # this is not empty only for no terminal
      self.name = name
      self.defining_productions = { }
      self.referring_productions = { }

    def is_terminal(self):
      return len(self.defining_productions) == 0

    def add_defining_production(self,idx):
      self.defining_productions[idx] = "YES"

    def add_referring_production(self,idx):
      self.referring_productions[idx] = "YES"

    def __str__(self):
      if len(self.name) == 1:
        ret = "'%s'" % self.name
      else:
        ret = "%s" % self.name
      if self.defining_productions or \
         self.referring_productions:
        ret = ret + " ("
        if self.defining_productions:
          ret = ret + " LHs:" 
          for l in self.defining_productions:
            ret = ret + " %d" % l
        if self.referring_productions:
          ret = ret + " RHs: "
          for l in self.referring_productions:
            ret = ret + " %d" % l
        ret = ret + " )"
      return ret


  def __init__(self,productions):
    if type(productions) != type([]):
      raise TypeError("Passed productions is not an array")

    self.symbols = { }
    self.productions = [  ]
    self.number_of_calculated_first_set = 0

    for prod in productions:
      self.add_production(prod)

  def get_symbol(self,name):
    if name not in self.symbols:
      symb = self.Symbol(name)
      self.symbols[name] = symb
    else:
      symb = self.symbols[name]
    return symb

  def is_terminal(self,name):
    if name not in self.symbols:
      raise ValueError("Symbol '%s' is not defined"%name)
    return self.symbols[name].is_terminal()
  
  def add_production(self,prod):
    if type(prod) != type([]) or len(prod) != 2 or\
       type(prod[1]) != type([]) or type(prod[0]) != type(""):
      raise TypeError("Production is not wellformed: %s"%prod)

    LH = prod[0]
    RH = prod[1]

    prod_idx = len(self.productions) + 1
    prod = self.Production(prod_idx,LH,RH)
    self.productions.append(prod)

    symb = self.get_symbol(LH)
    symb.add_defining_production(prod_idx)

    for rh in RH:
      symb = self.get_symbol(rh)
      symb.add_referring_production(prod_idx)
    

  def describe(self):
    print "Terminal Symbols:" 
    for symb_name in self.symbols:
      symb = self.symbols[symb_name]
      if symb.is_terminal():
        print "  %s" % symb

    print "Nonterminal Symbols:" 
    for symb_name in self.symbols:
      symb = self.symbols[symb_name]
      if not symb.is_terminal():
        print "  %s" % symb

    print "Rules:"
    for prod in self.productions:
      print "  %s"%(prod)
    

 
