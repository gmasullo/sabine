grammar_file=turing-machine.sg
parser_name=parser


turing: $(parser_name).o turing.o
	gcc -o turing $^


$(parser_name).c $(parser_name).h: $(grammar_file) ../../sabine/BanksGenerator.py $(banks_runtime)
	python ../../sabine/BanksGenerator.py  $(grammar_file) -o $(parser_name)  -r NeuNetReducer.NeuNetReducer -d grammar.output 

parser.o: parser.c
	@gcc -c -o parser.o parser.c -g 

turing.o: turing.c
	@gcc -c -o turing.o turing.c -g

clean:
	rm -f $(parser_name).c
	rm -f $(parser_name).h
	rm -f *.o
	rm -f *.pyc
	rm -f turing
	rm -f grammar.output

# vim:set noexpandtab:
