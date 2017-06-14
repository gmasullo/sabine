
grammars=context-dep optional recursive complex-tokens  token-type


grammar_files=$(addsuffix .sg,$(grammars))
source_files=$(addsuffix .c,$(grammars))
header_files=$(addsuffix .h,$(grammars))

#gcc_defines += -DSAB_TRACE

#other_flags += -Wall
#other_flags += -g

compile_flags=$(gcc_defines) $(includes) $(other_flags)

% : %.c
	@echo Building $@ from  $< 
	@gcc -o $@  $< $(compile_flags)


all: $(grammars)

optional.c optional.h: optional.sg  
	@python ../../sabine/BanksGenerator.py  optional.sg  -o optional  -d grammar.output 

token-type.c token-type.h: token-type.sg  
	@python ../../sabine/BanksGenerator.py  token-type.sg  -o token-type  -d grammar.output 

recursive.c recursive.h: recursive.sg  
	@python ../../sabine/BanksGenerator.py  recursive.sg  -o recursive  -d grammar.output 

complex-tokens.c complex-tokens.h: complex-tokens.sg  
	@python ../../sabine/BanksGenerator.py  complex-tokens.sg  -o complex-tokens  -d grammar.output 

context-dep.c context-dep.h: context-dep.sg  
	@python ../../sabine/BanksGenerator.py  context-dep.sg  -o context-dep  -d grammar.output 




clean:
	rm -f $(source_files) $(header_files)
	rm -f grammar.output
	rm -f $(grammars)
