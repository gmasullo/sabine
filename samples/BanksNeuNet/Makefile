
#grammar_file=./neural-network.sg
grammar_file=../../sabine/grammars/sqltoy.sg
parser_name=parser.c
banks_runtime=../../sabine/BanksRunTime/stream.c \
							../../sabine/BanksRunTime/tokenizer.c \
							../../sabine/BanksRunTime/leading.c\
							../../sabine/BanksRunTime/trailing.c 	

neunet: parser.o
	@echo "Build neunet"
	@gcc -o neunet parser.o

$(parser_name): $(grammar_file) ../../sabine/BanksGenerator.py $(banks_runtime)
	@python ../../sabine/BanksGenerator.py  $(grammar_file) -o $(parser_name)  -r NeuNetReducer.NeuNetReducer -d grammar.output


clean:
	rm -f $(parser_name)
	rm -f parser.o
	rm -f neunet

# vim:set noexpandtab:
