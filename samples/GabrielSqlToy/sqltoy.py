import pprint,sys,readline,math

import context
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator

import Schema

class DotCommand(object):
  def __init__(self,cmd,arg):
    self.cmd = cmd
    self.arg = arg
  def execute(self):
    print "Executing %s %s"%(self.cmd,self.arg)
    if self.cmd == "load":
      try:
        accepted, value = parser.parseFile(self.arg)
        if not accepted:
          print "ERROR: ",value
        else:
          print "ACCEPTED: ",value
      except IOError as err:
        print "ERROR:",err

class SqlReducer:
  def return_2nd(self,s,values):
    print "--->",values
    return values[1]
  def reduce_list_head(self,s,values):
    return  [ ]
  def reduce_list_tail(self,s,values):
    values[0].append(values[1])
    return  values[0]
  def reduce_dot_command(self,s,values):
    cmd = values[1]
    arg = values[2]
    return DotCommand(cmd,arg)
  def reduce_create_table(self,s,values):
    table_name = values[3]
    col_def_list = [ values[5] ]
    col_def_list.extend(values[6])
    table_schema = Schema.TableSchema(table_name,col_def_list)
    
  def reduce_col_def(self,s,values):
    name = values[0]
    tp = values[1]
    ret = Schema.ColumnDef(name,tp)
    return ret

  def reduce_constr_prim_key(self,s,values):
    print "PRIMARY CLAUSE",values

  def reduce_constr_confl_clause_null(self,v,values):
    nullable = True
    if values[0] != None:
      nullable = False

    return Schema.ColumnConstraintNull(nullable)

  def reduce_constr_confl_clause_unique(self,v,values):
    assert(False and "Not implemented")

  def reduce_constr_expr(self,v,values):
    assert(False and "Not implemented")

  def reduce_constr_default(self,v,values):
    print "DEFAULT",values

  def reduce_constr_collate(self,v,values):
    assert(False and "Not implemented")

  def reduce_col_constraint(self,v,values):
    #print "Col constr",values
    pass
    

  def accept(self,value):
    return value


grammar_filename = context.get_grammar_bundled_grammar_full_path("sqltoy.sg")

grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)


#pprint.PrettyPrinter(depth=6,width=200).pprint(grammar_data["grammar"])

generator =  HacketGenerator.fromDict(grammar_data,SqlReducer(),SemanticValuesManager(), {"verbose" : False })
parser=generator.generate()

prompt = ">> "
cont_prompt = ".. "
trace_parsing = False
prev_input = ""


# preload
init_filename = context.get_bundled_samples_full_path() + "/GabrielSqlToy/sakila-db/sakila-schema.sql"
print "Loading: ",init_filename
DotCommand("load",init_filename).execute()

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

   if accepted and value != None:
      value.execute()
      
print "Bye"

