# sabine examples
In this document, there are the three examples in the Bison documentation, ported to sabine. The text is partially taken from Bison documentation itself.

For help on how to install sabine, please check <PUT LINK HERE>

Please note that sabine is both a parser generator (like Bison is) and a "lexer" generator (like lex either GNU flex). So there is no need to create 
a function like "yylex" (either with flex or by hand) with sabine, that is handled by the generator itself by specifing the list of tokens.

In the examples, we'll mostly see the following components of a sabine source file:
- '%precode' part
- '%postcode' part
- Grammar specification
- Tokens specification
- Tokens/Non terminals symbol type definition

The '%precode' part of a sabine source is simply free C code that we'll be inserted in the output source file before the real parser code is generated. 
You can specify more than once the '%precode' part, each of the pieces will be appended to each other and then emitted:

'''
%precode %{
  // your c "pre" code goes here
%}
'''

Similary, '%postcode' is added after the actual parser code is generated. You can specify %postcode multiple times, with the same effects as '%precode':

'''
%precode %{
  // your c "pre" code goes here
%}
'''


Grammar specification is the grammar of the parser, the notation used is somehow a BNF, very similar to the one accepted by Bison (with the 
only exception that the semicolon ';' at the end of each productions is mandatory).
For each rule semanthic actions can be specified as well as in bison using the %{ %} couple. The "$" symbols are slightly different form Bison:

- Bison is using "$$" to indicate the semanthic value of the reduced symbol, sabine is using "$0" instead


## Reverse Polish Notation Calculator
The first example is that of a simple double-precision reverse polish notation calculator (a calculator using postfix operators). 
This example provides a good starting point, since operator precedence is not an issue. The second example will illustrate how operator precedence is handled.

Source file for this example is: rpcalc.sg in samples folder. We'll go through it just below.

First we declare the semanthic type of tokens marked as "float":

'''
%type float  %target-type "double" %field v_double  %conv-func atof
'''

With the above we are saying that  there is a semanthic type called "float", which is marked to C type "double". The type is stored in the field "v_double" of the union 
that the genrator uses to store the semathic values (this is somehow a limitation compared to bison, in which user can define the "overall" semanthic type with YYSTYPE).
Last part, the one marked with %conf-func it the function used to convert from the string representation in the lexer to the actual c type: in the case above we can simply
use the standard function atof. Please note that the convertion function must always have the prototype:

'''
sem_type ()(char * )
'''


Next in the file, we have a precode section. We simply need to include "math.h", to have math functions prototypes.

'''
%precode %{
#include <math.h>
%}
'''

Then:

'''
%postcode %{
int parse_stdin(void * );
int main() {
   parse_stdin(0);
}
%}
'''



Then we have the grammar:

'''
// the grammar
input
	: line
  | input line
  ;

line
 : CR %{ printf("VOILA\n"); %}
 | exp CR %{ printf(">%f\n",$1); %}
 ;

exp <float>
	: NUM 
  | exp exp '+'   %{ $0 = $1 + $2; %}
  | exp exp '-'   %{ $0 = $1 - $2; %}
  | exp exp '**'   %{ $0 = $1 * $2; %}
  | exp exp '/'   %{ $0 = $1 / $2; %}
  // Exponentiation 
  | exp exp '^'   %{ $0 = pow($1,$2); %}
  // Unary minus   
  | exp 'n'       %{ $0 = -$1; %}
  ;
'''


The groupings of the rpcalc "language" defined here are the expression (given the name exp), the line of input (line), 
and the complete input transcript (input). Each of these nonterminal symbols has several alternate rules, joined by the `|' punctuator which is read as "or". 
The following sections explain what these rules mean.

The semantics of the language is determined by the actions taken when a grouping is recognized. The actions are the C code that appears inside braces. See section Actions.

You must specify these actions in C, but Bison provides the means for passing semantic values between the rules. In each action, the pseudo-variable $0 stands 
for the semantic value for the grouping that the rule is going to construct. Assigning a value to $0 is the main job of most actions. 
The semantic values of the components of the rule are referred to as $1, $2, and so on.

## Infix Notation Calculator: calc
We now modify rpcalc to handle infix operators instead of postfix. Infix notation involves the concept of operator precedence and the need for parentheses nested to arbitrary depth. Here is the Bison code for `calc.y', an infix desk-top calculator.

## Multi-Function Calculator: mfcalc
Now that the basics of Bison have been discussed, it is time to move on to a more advanced problem. The above calculators provided only five functions, `+', `-', `*', `/' and `^'. It would be nice to have a calculator that provides other mathematical functions such as sin, cos, etc.

