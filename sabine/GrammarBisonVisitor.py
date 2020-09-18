from sabine.Grammar import Grammar

class GrammarBisonVisitor(Grammar.Visitor):
  """
    This is a Grammar visitor that will generate a description
    of the visited grammar that is compatible with the language
    used by Bison.. 
  """
  def __init__(self,filename,precode=None,postcode=None):
    self.filename = filename
    self.file = None
    self.precode = precode
    self.postcode = postcode

  def set_file_name(self,filename):
    self.filename = filename

  def begin_visit(self):
    self.file = open(self.filename,"w")

  def visit_terminals(self,symbols):
     self.file.write( "/* Terminals: */\n")
     for t in symbols:
       if len(t.name) == 1:
         self.file.write("%%token '%s'\n"%t.name)
       else:
         self.file.write("%%token %s\n"%t.name)

  def begin_production_visit(self,n_of_productions,start_symbol):
    self.file.write("%%start %s\n"%start_symbol)
    if self.precode != None:
      self.file.write("%{\n");
      self.file.write(self.precode);
      self.file.write("%}\n");
    self.file.write("%%\n")

  def visit_precedence(self,prec_list):
    for prec in prec_list:
      if prec[0] == Grammar.ASSOC_RITE:
        self.file.write("%right")
      elif prec[0] == Grammar.ASSOC_LEFT:
        self.file.write("%left")
      else:
        assert(False)
      for symb in prec[1]:
        if len(symb) == 1:
          self.file.write(" '%s'"%symb)
        else:
          self.file.write(" '%s'"%symb)
      self.file.write("\n")

  def visit_production(self,symb,prods):
    n = len(symb.name) + 1
    for i in range(len(prods)):
      prod = prods[i]
      if i == 0:
        self.file.write("%s :"%prod.LH)
      else:
        self.file.write(" " * n +  "|")
      for symb in prod.RH:
        if len(symb) == 1:
          self.file.write(" '%s'"%symb)
        else:
          self.file.write(" %s"%symb)
      self.file.write("\n") 
    self.file.write(" " * n +  ";\n")

  def end_visit(self):
    if self.postcode != None:  
      self.file.write("%%")
      self.file.write(self.postcode)
    self.file.close()
