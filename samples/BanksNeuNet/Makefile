
grammar_file=../../sabine/grammars/neural-network.sg

neunet: parser.py
	@echo "Build neunet"


parser.py: $(grammar_file)
	@python ../../sabine/BanksGenerator.py  $(grammar_file) -o parser.py  -r NeuNetReducer.NeuNetReducer


# vim:set noexpandtab:
