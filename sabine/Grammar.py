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

class PDA:
  class State:
    class Shift:
      def __init__(self,symb_name,dest_state_idx):
        if type(dest_state_idx) != type(1):
          raise TypeError("Expected integer but received %s"%dest_state_idx)
        self.dest = dest_state_idx
        self.symb = symb_name
      def __str__(self):
        return "%s - shift and go to state %d"%(self.symb,self.dest)

    class Goto:
      def __init__(self,symb_name,dest_state_idx):
        if type(dest_state_idx) != type(1):
          raise TypeError("Expected integer but received %s"%dest_state_idx)
        self.dest = dest_state_idx
        self.symb = symb_name
      def __str__(self):
        return "%s - go to state %d"%(self.symb,self.dest)

    class Reduce:
      def __init__(self,symb_name,rule_number):
        if type(rule_number) != type(1):
          raise TypeError("Expected integer but received %s"%dest_state_idx)
        self.rule = rule_number
        self.symb = symb_name
      def __str__(self):
        return "%s - reduce using rule %d"%(self.symb,self.rule)

    def __init__(self,idx,items,grammar):
      self.idx = idx
      self.core = deepcopy(items)
      self.closure = [ ]
      self.shifts = [ ]
      self.gotos = [ ]
      for item in items:
        cl = grammar.item_closure(item)
        self.closure.extend(cl)

    def get_next_symbols(self):
      ret = { }
      for item in self.closure:
        symb = item.get_next_symbol()
        if symb in ret:
          ret[symb].append(item)
        else:
          ret[symb] = [ item ]
      return ret

    def add_shift(self,symb,next_state):
      if type(symb) != type(""):
        raise "Symbol should be a string, it is instead '%s'"%symb
      if type(next_state) != type(1):
        raise "next_state should be an integer, it is instead '%s'"%snext_state
      shift = self.Shift(symb,next_state)
      self.shifts.append(shift)
      return shift

    def add_goto(self,symb,next_state):
      if type(symb) != type(""):
        raise "Symbol should be a string, it is instead '%s'"%symb
      if type(next_state) != type(1):
        raise "next_state should be an integer, it is instead '%s'"%snext_state
      goto = self.Goto(symb,next_state)
      self.gotos.append(goto)
      return goto

    def describe(self,describe_closure=False):
      print "State: ",self.idx
      if describe_closure:
        for item in self.closure:
          print "  %s"%item
      else:
        for item in self.core:
          print "  %s"%item

      for shift in self.shifts:
        print "  %s"%shift

  def __hash_items__(self,items):
    ret = ""
    items = sorted(items)
    for t in items:
      ret = ret + "%d:%d_" % (t.prod.idx,t.pos)
    return ret


  def __handle_symbol__(self,symbol,items,grammar):
    if symbol == None:
      return
    print "  symbol: '%s'"%symbol, " items ",items

    is_terminal = grammar.is_terminal(symbol)
    new_items = [ ]
    for item in items:
      new_item = item.advance()
      new_items.append(new_item)
    new_state = self.new_state(new_items,grammar)
    if is_terminal:
      tr = new_state.add_shift(symbol,new_state.idx)
    else:
      tr = new_state.add_goto(symbol,new_state.idx)
    print "    %s"%tr
      
      

  def __init__(self,grammar):
    self.states = [ ]

    starting_prod = grammar.productions[0]
    item = grammar.Item(starting_prod,0)

    state = self.new_state([item],grammar)
    idx = 0

    visited = {}

    while idx < len(self.states):
      state = self.states[idx]
      state.describe(describe_closure=False)

      n = state.get_next_symbols()
      for symb in  n:
        items = n[symb]
        items_hash = self.__hash_items__(items)
        if items_hash in visited:
          continue
        visited[items_hash] = "YES"
        self.__handle_symbol__(symb,items,grammar)
#        if symb == None:
#          continue
#        new_items = [ ]
#        for it in items:
#          nit = it.advance()
#          if nit is None:
#            print "GENERATE A REDUCE???"
#          else:
#            new_items.append(nit)
#        if len(new_items) > 0:
#          new_state = self.new_state(new_items,grammar)
#          print "   %s go to state %d"%(symb,new_state.idx)

      idx = idx + 1
      if idx >= 50:
        sys.exit(1)

  def new_state(self,core,grammar):
    idx = len(self.states)
    state = self.State(idx,core,grammar)
    self.states.append(state)
    return state


class Grammar:
  class Item:
    def __init__(self,prod,pos=0):
      if pos > len(prod.RH):
        raise ValueError("Pos is too high %d, max is %d"%(pos,len(prod.RH)))
      self.prod = prod
      self.pos = pos

    def __cmp__(self,other):
      if self.prod < other.prod:
        return -1
      elif self.prod > other.prod:
        return 1
      elif self.pos < other.pos:
        return -1
      elif self.pos > other.pos:
        return 1
      return 0

    def __str__(self):
      ret = "[%02d]"%self.prod.idx + self.prod.LH + " <="
      for i in range(len(self.prod.RH)):
        if i == self.pos:
          ret = ret + " ."
        ret = ret + " " + self.prod.RH[i]
      if self.pos == len(self.prod.RH):
        ret = ret + "."
      return ret

    def __repr__(self):
      return "%d:%d"%(self.prod.idx,self.pos)

    def advance(self):
      if self.pos >= len(self.prod.RH):
        return None
      return self.__class__(self.prod,self.pos + 1)

    def get_next_symbol(self):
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
      return None
    return self.symbols[name]

  def add_symbol(self,name):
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

    if len(self.productions) == 0:
      prod = self.Production(0,"$accept",[ LH, "$end" ])
      symb = self.add_symbol("$accept")
      symb.add_defining_production(0)
      symb = self.add_symbol("$end")
      symb.add_referring_production(0)
      self.productions.append(prod)

    prod_idx = len(self.productions)
    prod = self.Production(prod_idx,LH,RH)
    self.productions.append(prod)

    symb = self.add_symbol(LH)
    symb.add_defining_production(prod_idx)

    for rh in RH:
      symb = self.add_symbol(rh)
      symb.add_referring_production(prod_idx)
  
  def get_production(self,prod_idx):
    if prod_idx < 0 or prod_idx >= len(self.productions):
      raise ValueError("Invalid production index: %d"%prod_idx)
    return self.productions[prod_idx]

    
  def item_closure(self,item):
    closure = [ item ]
    visited = { }

    idx = 0
    while idx < len(closure):
      item = closure[idx]
      symbol = self.get_symbol(item.get_next_symbol())
      if symbol is not None:
        if symbol not in visited:
          visited[symbol] = "YES"
          for prod_idx in symbol.defining_productions:
            prod = self.get_production(prod_idx)
            closure.append(self.Item(prod))
      idx = idx + 1

    return closure
    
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
    

 
