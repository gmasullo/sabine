
grammars=optional recursive


grammar_files=$(addsuffix .sg,$(grammars))
source_files=$(addsuffix .c,$(grammars))
header_files=$(addsuffix .h,$(grammars))


all: $(grammars)

optional.c optional.h: optional.sg  
	echo $(grammar_files)
	@python ../../sabine/BanksGenerator.py  optional.sg  -o optional  -d grammar.output 

recursive.c recursive.h: recursive.sg  
	echo $(grammar_files)
	@python ../../sabine/BanksGenerator.py  recursive.sg  -o recursive  -d grammar.output 



clean:
	rm -f optional.c optional.h
	rm -f recursive.c recursive.h
	rm -f grammar.output
	rm -f $(grammars)
