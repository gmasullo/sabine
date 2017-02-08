grammar_file=turing-machine.sg
parser_name=parser
#gcc_defines=-DSAB_TRACE

all: turing

turing: $(parser_name).o main.o turing-machine.o
	gcc -o turing $^

$(parser_name).c $(parser_name).h: $(grammar_file) ../../sabine/BanksGenerator.py $(banks_runtime)
	python ../../sabine/BanksGenerator.py  $(grammar_file) -o $(parser_name)  -r NeuNetReducer.NeuNetReducer -d grammar.output 

#parser.o: parser.c
#	@gcc -c -o parser.o parser.c -g 
#
#main.o: main.c
#	@gcc -c -o turing.o turing.c -g

%.o : %.c
	@gcc -c $< -o $@ $(gcc_defines)

clean:
	rm -f $(parser_name).c
	rm -f $(parser_name).h
	rm -f *.o
	rm -f *.pyc
	rm -f turing
	rm -f grammar.output

# vim:set noexpandtab:
