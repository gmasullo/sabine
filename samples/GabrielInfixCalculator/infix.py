import pprint,sys,readline,math,traceback
import context
from CalculatorReducer import Calculator
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator



grammar_filename = context.get_grammar_bundled_grammar_full_path("InfixCalculator.sg")

grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)
#pprint.PrettyPrinter(depth=6,width=200).pprint(grammar_data)

generator =  HacketGenerator.fromDict(grammar_data,Calculator(),SemanticValuesManager(), { "verbose" : False })

print ("\n*** GabrielInfixCalculator example - v1.0 ***\n")
print ("""this is a small infix calculator generated from a textual grammar by GabrielGenerator """)
parser=generator.generate()
print ("""

  press ctrl-D to exit
  type 'flist' to get function list
""")

prompt = ">> "
cont_prompt = ".. "
trace_parsing = False
prev_input = ""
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
   try:
     accepted, value = parser.parseString(prev_input + line,trace_parsing)
   except TypeError as e:
    print (e)
    accepted = False
    value = "%s"%e
   
   ## very rudimental way to understand we can 'retry' adding more input
   if not accepted and value == "Unexpected end of input seen":
     prev_input = prev_input + line
   elif not accepted:
     print ("ERROR: ",value)
     prev_input = ""
   else:
     prev_input = ""
print ("Bye")

