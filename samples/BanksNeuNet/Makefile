
#grammar_file=./neural-network.sg
grammar_file=../../sabine/grammars/sqltoy.sg
parser_name=parser.c
banks_runtime=../../sabine/BanksRunTime/stream.c \
							../../sabine/BanksRunTime/tokenizer.c \
							../../sabine/BanksRunTime/leading.c\
							../../sabine/BanksRunTime/trailing.c 	

neunet: parser.o reducer.o
	@echo "Build neunet"
	@gcc -o neunet parser.o reducer.o


parser.o: parser.c
	@gcc -c -o parser.o parser.c

reducer.o: reducer.c
	@gcc -c -o reducer.o reducer.c

$(parser_name): $(grammar_file) ../../sabine/BanksGenerator.py $(banks_runtime)
	@python ../../sabine/BanksGenerator.py  $(grammar_file) -o $(parser_name)  -r NeuNetReducer.NeuNetReducer -d grammar.output


skeleton:
	@python ../../sabine/BanksGenerator.py  $(grammar_file) -k reducer.c -r reducer_t
	

clean:
	rm -f $(parser_name)
	rm -f parser.o
	rm -f reducer.o
	rm -f neunet
	rm -f *.pyc

# vim:set noexpandtab:
