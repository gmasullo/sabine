# HacketGenerator documentation

Hacket is a parser generator generating an "online" python parser class. The generated parse have the following methods:

<pre>parseString(self,string,trace_parsing=False,max_iterations=100000)</pre>
Which will parse a string according to the provided grammar.

<pre>parseFile(self,filename,trace_parsing=False,max_iterations=100000)</pre>
Which will parse a file according to the provided grammar.

Hacket is created passing the grammar and tokenizer as python structures. 



