Token definition
================

A token is defined as follow:

  token_name  := reg_exp declarators


- token_name is the label used to identify the token in the grammar rules. 
- reg_exp is the specification of what the token matches in the input file.
- declarators is a list of one (or more) specificier for the token type either actions on the token


reg_exp
-------


Simple reg_exp:
  - string: "text here"
  - char:  'c'
  - char_set: ['a' 'b' 'c' '0'..'9']



