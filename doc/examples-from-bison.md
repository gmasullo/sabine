In this document, there are the three examples in the Bison documentation, ported to sabine. The text is partially taken from Bison documentation itself.
Please note that sabine is both a parser generator (like Bison is) and a "lexer" generator (like lex either GNU flex). So there is no need to create a function like "yylex" (either with flex or by hand) with sabine, that is
handled by the generator itself by specifing the list of tokens.

In the examples, we'll mostly see the following components of a sabine source file:
- '%precode' part
- '%postcode' part
- Grammar specification
- Tokens specification
- Tokens/Non terminals symbol type definition

The '%precode' part of a sabine source is simply free C code that we'll be inserted in the output source file before the real parser code is generated. You can specify more than once
the '%precode' part, each of the pieces will be appended to each other and then emitted.

Similary, '%postcode' is added after the actual parser code is generated. You can specify %postcode multiple times, with the same effects as '%precode'.

Grammar specification is the grammar of the parser, the notation used is a BNF, very similar to the one accepted by Bison (with the only exception that the semicolon ';' at the end of each productions is mandatory).
For each rule semanthic actions can be specified as well as in bison using the %{ %} couple. The "$" symbols are slightly different form Bison:

- Bison is using "$$" to indicate the semanthic value of the reduced symbol, sabine is using "$0" instead


Reverse Polish Notation Calculator
=======
The first example is that of a simple double-precision reverse polish notation calculator (a calculator using postfix operators). This example provides a good starting point, since operator precedence is not an issue. The second example will illustrate how operator precedence is handled.

Source file for this example is: rpcalc.sg

To generate the parse source do the following:

python ../sabine/BanksGenerator.py ../samples/rpcalc.sg -o rpcalc
gcc -o rpcalc.o rpcalc.c   -DSAB_TRACE_TOKENIZER




Infix Notation Calculator: calc
=======
We now modify rpcalc to handle infix operators instead of postfix. Infix notation involves the concept of operator precedence and the need for parentheses nested to arbitrary depth. Here is the Bison code for `calc.y', an infix desk-top calculator.

Multi-Function Calculator: mfcalc
====
Now that the basics of Bison have been discussed, it is time to move on to a more advanced problem. The above calculators provided only five functions, `+', `-', `*', `/' and `^'. It would be nice to have a calculator that provides other mathematical functions such as sin, cos, etc.

