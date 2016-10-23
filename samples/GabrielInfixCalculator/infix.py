import pprint,sys
import context
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator

class Calculator:
  def __init__(self):
    self.name_space = { }
  def calc_plus(self,s,values):
    return values[0] + values[2]
  def calc_minus(self,s,values):
    return values[0] - values[2]
  def calc_star(self,s,values):
    return values[0] * values[2]
  def calc_slash(self,s,values):
    return values[0] / values[2]
  def accept_expr(self,s,values):
    print "EXP",values
    return values[0]
  def calc_var(self,s,values):
    var_name = values[0]
    if var_name in self.name_space:
      return self.name_space[var_name]
    return 0
  def calc_par(self,s,values):
    return values[1]
  def accept(self,value):
    print "ACCEPT: ",value

grammar_filename = context.get_grammar_bundled_grammar_full_path("InfixCalculator.sg")

grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)
pprint.PrettyPrinter(depth=6,width=200).pprint(grammar_data)

generator =  HacketGenerator.fromDict(grammar_data,Calculator(),SemanticValuesManager(), { "verbose" : False })

print "\n*** GabrielInfixCalculator example - v1.0 ***\n"
print """
  this is a small infix calculator generated from a textual grammar by GabrielGenerator
"""
parser=generator.generate()
print """

  press ctrl-D to exit
"""

prompt = ">> "
trace_parsing = False
while True:
 try:
   line = raw_input(prompt)
 except EOFError:
  print 
  break
 if line == 'stop':
   break
 if line != "":
   accepted, value = parser.parseString(line,trace_parsing)
   if not accepted:
    print "ERROR: ",value
print "Bye"

