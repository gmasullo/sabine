SABINE
======

A parger generator (framework!?!) written in python.

DFA and NFA classes
-------------------
Please wait....

Grammar and PDA classes
-----------------------
A Grammar is used to model...well...a grammar and a PDA is used to model a Push Down Automata. A PDA can be created
once that you have a grammar.

Let's make some example, starting with something simple: you want to create a grammar describing inputs composed
by the following sequence of symbols:

 "Hello" and "Wolrd"

Please note that grammars and a PDAs dont know anything about symbols, they only know if a symbol is terminal or not.

To create such a grammar you can do like this:

```
Python 2.7.10 (default, Feb 22 2019, 21:55:15)
[GCC 4.2.1 Compatible Apple LLVM 10.0.1 (clang-1001.0.37.14)] on darwin
Type "help", "copyright", "credits" or "license" for more information.
>>> from Grammar import Grammar
>>> example_grammar = Grammar("example", [ [ "input", [ "Hello", "World" ]]])
```

Once you created it, you can ask the grammar to describe itself:

```
>>> example_grammar.describe()
Terminal Symbols:
  World ( RHs:  1 )
  Hello ( RHs:  1 )
  $end ( RHs:  0 )
Nonterminal Symbols:
  input ( LHs: 1 )
    follow set: ['$end'] first set: ['Hello']
  $accept ( LHs: 0 )
    follow set: [] first set: ['Hello']
Rules:
  [00] $accept := input $end
  [01] input := Hello World
```

First thing first, the grammar is telling you that it has three terminal symbols: `World`, `Hello` and `$end` and two nonterminal
symbols: `input` and `$accept`.
`$end` and `$accept` are symbols created by the grammar, more on them later.

Beside each symbols, you can see the rules where they appear (either as Right Hand (`RHs`) or Left Hand (`LHs`)). You can
see that `World` and `Hello` appear on rule 1 and so on.

Please note that terminal symbols can only appear as right hand symbol, by definition, while nonterminal ones can appear
on both side of a production.

Nonterminal symbols have also some more information to them: "follow set" and "first set"; the former is a set of terminal symbols
that can appear in a valid input just after the nonterminal they refer to, the latter is the set of symbols that can appear
in a valid input that reduce to the nonterminal.

Last but not least, the grammar is telling that it has two rules. The first one is created automatically by the grammar it
self.

Now, let's generate a PDA from that grammar and get its description:

```
>>> from Grammar import PDA
>>> example_pda = PDA(example_grammar)
>>> example_pda.describe()
This grammar has 0 conflicts

State: 0
  [00]$accept <= . input $end
  [01]input <= . Hello World
     if input, then go to state 1
     if Hello then shift and go to state 2

State: 1
  [00]$accept <= input . $end
     accept rule 0

State: 2
  [01]input <= Hello . World
     if World then shift and go to state 3

State: 3
  [01]input <= Hello World.
     $default: as default reduce using rule 1 (input)
```
