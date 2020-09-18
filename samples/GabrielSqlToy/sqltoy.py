import pprint,sys,readline,math

import context
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator
from SqlReducer import SqlReducer
from Table import Table

prompt = ">> "
cont_prompt = ".. "
trace_parsing = True
prev_input = ""


class DotCommand(object):
  def __init__(self,cmd,arg):
    self.cmd = cmd
    self.arg = arg
  def execute(self):
    print ("Executing %s %s"%(self.cmd,self.arg))
    if self.cmd == "load":
      try:
        accepted, value = parser.parseFile(self.arg,False)
        if not accepted:
          print ("ERROR: ",value)
        else:
          print ("ACCEPTED: ",value)
          if type(value) == type([]):
            for schema in value:
              table = Table(schema)
      except IOError as err:
        print ("ERROR:",err)

grammar_filename = context.get_grammar_bundled_grammar_full_path("sqltoy.sg")

grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)

#pprint.PrettyPrinter(depth=6,width=200).pprint(grammar_data)
generator =  HacketGenerator.fromDict(grammar_data,SqlReducer(),SemanticValuesManager(), {"verbose" : False })
parser=generator.generate()



# preload
#init_filename = context.get_bundled_samples_full_path() + "/GabrielSqlToy/sakila-db/sakila-tables.sql"
#print "Loading: ",init_filename
#DotCommand("load",init_filename).execute()
data_filename = context.get_bundled_samples_full_path() + "/GabrielSqlToy/sakila-db/sakila-data-film.sql"
print ("Loading: ",data_filename)
DotCommand("load",data_filename).execute()

while True:
 try:
   if prev_input != "":
     line = input(cont_prompt)
   else:
     line = input(prompt)
 except EOFError:
  print ()
  break
 if line == 'stop':
   break
 if line != "":
   accepted, value = parser.parseString(prev_input + line,trace_parsing)
   
   ## very rudimental way to understand we can 'retry' adding more input
   if not accepted and value == "Unexpected end of input seen":
     prev_input = prev_input + line
   elif not accepted:
     print ("ERROR: ",value)
     prev_input = ""
   else:
     prev_input = ""

   if accepted and value != None and type(value) != type([]):
      value.execute()
   elif type(value) == type([]):
     for schema in value:
        table = Table(schema)

      
print ("Bye")

