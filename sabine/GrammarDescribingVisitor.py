from Grammar import Grammar

class GrammarDescribingVisitor(Grammar.Visitor):
  """
    This is a simple Grammar visitor. 
    It is just meant to dump grammar content and to 
    be used as a template to develop other visitors
  """
  def begin_visit(self):
    print "Visiting grammar"

  def visit_terminals(self,symbols):
     print "Terminals:"
     for t in symbols:
        print "  >",t.name

  def visit_nonterminals(self,symbols):
     print "Non Terminals:"
     for t in symbols:
        print "  >",t.name

  def begin_production_visit(self,n_of_productions):
    print "Productions: "

  def visit_production(self,symb,prods):
    n = len(symb.name) + 2
    for i in range(len(prods)):
      prod = prods[i]
      if i == 0:
        print "  %s :"%prod.LH,
      else:
        print " " * n,  "|",
      for symb in prod.RH:
        if len(symb) == 1:
          print " '%s'"%symb,
        else:
          print " %s"%symb,
      print 
    print " " * n,  ";"


  def end_production_visit(self):
     pass
  def end_visit(self):
     pass
