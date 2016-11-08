import pprint,sys,readline,math
import context
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator

class SqlReducer:
  def reduce_list_head(self,s,values):
    return  [ ]
  def reduce_list_tail(self,s,values):
    values[0].append(values[1])
    return  values[0]

grammar_filename = context.get_grammar_bundled_grammar_full_path("sqlite.sg")

grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)

#pprint.PrettyPrinter(depth=6,width=200).pprint(grammar_data)

generator =  HacketGenerator.fromDict(grammar_data,SqlReducer(),SemanticValuesManager(), {"verbose" : False })
parser=generator.generate()

prompt = ">> "
cont_prompt = ".. "
trace_parsing = True
prev_input = ""
while True:
 try:
   if prev_input != "":
     line = raw_input(cont_prompt)
   else:
     line = raw_input(prompt)
 except EOFError:
  print 
  break
 if line == 'stop':
   break
 if line != "":
   accepted, value = parser.parseString(prev_input + line,trace_parsing)
   
   ## very rudimental way to understand we can 'retry' adding more input
   if not accepted and value == "Unexpected end of input seen":
     prev_input = prev_input + line
   elif not accepted:
     print "ERROR: ",value
     prev_input = ""
   else:
     prev_input = ""
print "Bye"

