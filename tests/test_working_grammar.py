
import subprocess,os

parser_code = """
%postcode %{
#include <stdio.h>
int parse_string(const char*, void*);
int main(int ac, char** av) {
    if(ac != 2) return 33;
    return parse_string(av[1],0);
}
%}
"""

def remove_parser_exe():
    subprocess.call(["rm","parser"])

def produce_parser_exe_from_string(grammar_text, delete_outputs=True):
    grammar_filename = "gram.sg"
    with open(grammar_filename,"w") as f:
        f.write(grammar_text)
        f.write(parser_code)
    produce_parser_exe_from_file(grammar_filename, delete_outputs)


def produce_parser_exe_from_file(grammar_filename, delete_outputs=True):
    subprocess.run(['sabine',grammar_filename])
    subprocess.run(['gcc',"-oparser", "sabine-parser.c"]) #, "-DSAB_TRACE_TOKENIZER"])
    if delete_outputs:
        subprocess.call(["rm", grammar_filename])
        subprocess.call(["rm", "sabine-parser.c"])
        subprocess.call(["rm", "sabine-parser.h"])

def run_parser_against_inputs(grammar_text, inputs):
    produce_parser_exe_from_string(grammar_text)
    assert(type(inputs) == type([]))
    for inp in inputs:
        assert(type(inp) == type([]))
        assert(len(inp) == 2)      
        ret = subprocess.call(["./parser",inp[0]])
        assert(ret == inp[1])
        

def test_simple_literal():
    run_parser_against_inputs("""input : "gianni" ;""",[ 
       [ "gianni", 0 ],    # whole parsed
       [ "giannio", 1 ],   # partially parsed
       [ "puppa", 2 ]      # nothing parsed
    ])
    remove_parser_exe()

def test_little_more_complex_tokenizer():
    run_parser_against_inputs("""
   input : "gianni" | identifier ;
   identifier := ['a'] ['a']*
""",
    [ 
       [ "gianni", 0 ],
       [ "aaaaa", 0 ],
       [ "aaaaap ", 1 ],
       [ "aaaaag ", 1 ] 
    ])
    remove_parser_exe()

def test_list_of_tokens():
    run_parser_against_inputs("""
   input : input token | token ;
   token : "gianni" | identifier ;
   identifier := ['a'] ['a']*
""",
    [ 
       [ "gianni", 0 ],
       [ "aaaaa", 0 ],
       [ "aaaaap", 1 ],
       [ "aaaaag", 1 ],
       [ "aaaaagianni", 0 ] 
    ])
    remove_parser_exe()
