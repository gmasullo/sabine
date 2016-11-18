import pprint,sys,readline,math

import context
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator



grammar_filename = context.get_grammar_bundled_grammar_full_path("neural-network.sg")
grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)
generator =  HacketGenerator.fromDict(grammar_data,NeuNetReducer(),SemanticValuesManager(), {"verbose" : False })
input_file = "test.nt"
parser=generator.generate()

print parser.parseFile(input_file)


