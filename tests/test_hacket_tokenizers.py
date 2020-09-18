# this is a test for using different tokenizer
# in HacketGenerator

import pprint,unittest
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator

class Reducer:
  def __init__(self):
    pass
  def accept(self,value):
    print ("Accepted ",value)
  def reduce_list_head(self,s,values):
    return  [ ]
  def reduce_list_tail(self,s,values):
    values[0].append(values[1])
    return  values[0]



grammar = """
%grammar "infix-calculator"
%accept "accept"

%right "**"
%right "*","/"
%right "+","-"

input : input_el ( ";" input_el ) * 
      ; 

input_el 
  : expr
  | assign
  ;

c_style_comment : c_style_start c_style_text c_style_stop ;

assign : VAR '=' expr ;

expr : expr  '+' expr  
     | expr '-' expr  
     | expr '*' expr  
     | expr '/' expr  
     | expr '**' expr 
     | '(' expr ')'  
     | NUM
     | VAR
     | VAR   '(' (expr (',' expr )* )')' 
     | long_string
     ;

long_string : triple_quotation long_string_body ;
%tokenact triple_quotation <pushtknr:long_string>

triple_quotation := "---"

c_style_start := "/*" %ignore

%tokenact c_style_start <pushtknr:c_comment>

%fragment digit 
  := [ '0'..'9' ]

%fragment float_const_1 
  :=   @digit + 

%fragment float_const_2 
  :=   @digit * "."  @digit +  

%fragment float_const_3 
  :=   @digit + "."  @digit *  

%fragment start_ident
  := [ 'A'..'Z' 'a'..'z' '_']

%fragment rest_ident
  := [ 'A'..'Z' 'a'..'z' '_' '0'..'9']

NUM := "-" ? (@float_const_1 | @float_const_2 | @float_const_3) <float_const>
VAR := @start_ident @rest_ident * <string>
BLANKS := [ ' ' '\\t' '\\r' '\\n' ]+ %ignore

%tokenizer c_comment {
  c_style_stop := "*/" %ignore
  c_style_text := . %ignore
  c_style_text_new_line := '\\n' %ignore
  %tokenact c_style_stop <poptknr>
}

%tokenizer long_string {
  long_string_body := "---" <string>
  long_string_char := . %moreinput
  long_string_new_line := '\\n' %moreinput
  %tokenact long_string_body <poptknr>
}
"""

class HacketMultipleTokenizers(unittest.TestCase):
    def test_base(self):
        grammar_data = GabrielLoader.get_parser_data_from_string(grammar)
        generator =  HacketGenerator.fromDict(grammar_data,Reducer(),SemanticValuesManager(), { "verbose" : False })
        parser = generator.generate()

        ret = parser.parseString("""
        /* header header 
                 rullo
              */
              1+2;/* commento commento*/
              3+4;
              ---this is a long string 
        with newlines on it
              
         zes
              ---;
              5+6
        """,False)
        self.assertEqual(ret[0],True)

if __name__ == "__main__":
    unittest.main()
