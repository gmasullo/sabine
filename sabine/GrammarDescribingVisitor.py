from sabine.Grammar import Grammar
import sys

class GrammarDescribingVisitor(Grammar.Visitor):
  """
    This is a simple Grammar visitor. 
    It is just meant to dump grammar content and to 
    be used as a template to develop other visitors
  """
  def __init__(self,output_filename=None):
    self.output_filename = output_filename
    self.file = None

  def __select_file__(self):
    if self.file == None:
      return sys.stdout
    return self.file

  def begin_visit(self):
    if self.output_filename != None:
      self.file = open(self.output_filename,"w")

  def visit_terminals(self,symbols):
     f = self.__select_file__()
     f.write("Terminals:\n")
     for t in symbols:
        f.write("  >"+t.name+"\n")

  def visit_nonterminals(self,symbols):
     f = self.__select_file__()
     f.write("Non Terminals:\n")
     for t in symbols:
        f.write("  >"+t.name+"\n")

  def begin_production_visit(self,n_of_productions):
    f = self.__select_file__()
    f.write("Productions:\n")

  def visit_production(self,symb,prods):
    f = self.__select_file__()
    n = len(symb.name) + 2
    for i in range(len(prods)):
      prod = prods[i]
      if i == 0:
        f.write("  %s :"%prod.LH)
      else:
        f.write(" " * n +  "|")
      for symb in prod.RH:
        if len(symb) == 1:
          f.write(" '%s'"%symb)
        else:
          f.write(" %s"%symb)
      f.write("\n") 
    f.write(" " * n +  ";\n")

