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

