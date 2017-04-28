# branch master - this is only a test
sources= main.c turing-machine.c expr.c tape.c c64ram.c tape-device.c constant-pool.c 
externals=lua-5.3.4/src/liblua.a
platform=macosx
includes=-Ilua-5.3.4/src
examples=c64.turing

#gcc_defines += -DSAB_TRACE
#gcc_defines += -DGET_CONSTANT_AS_FUNCTION
#gcc_defines += -DNDEBUG

compile_flags=$(gcc_defines) $(includes)

define echo
	@GREEN='\033[0;31m';NC='\033[0m';printf "[$${GREEN}%-3s$${NC}] %s\n" "$(1)" "$(2)"
endef

define g_rm
	$(call echo,RM,$1)
	@rm -f $1
endef

define g_link
	$(call echo,LNK,$1)
	@gcc $1
endef

ccyellow=$(echo -e "33[1;33m")
ccend=$(shell echo -e "33[0m")

grammar_file=turing-machine.sg
parser_name=parser

objs= $(parser_name).o $(sources:.c=.o) 
dep_files=$(sources:.c=.d)

all: turing examples

examples:
	@cd machines && make c64
turing: $(objs) $(externals)
	$(call echo,LNK,$^)
	@gcc -o turing $^

$(parser_name).c $(parser_name).h: $(grammar_file) ../../sabine/BanksGenerator.py $(banks_runtime)
	$(call echo,SAB,$(grammar_file))
#@python ../../sabine/BanksGenerator.py  $(grammar_file) -o $(parser_name)  -r NeuNetReducer.NeuNetReducer -d grammar.output
	@python ../../sabine/BanksGenerator.py  $(grammar_file) -o $(parser_name)  -d grammar.output 

lua-5.3.4/src/liblua.a:
	@echo "***********************************"
	@echo "Bulding external lib: lua"
	@echo "***********************************"
	@cd lua-5.3.4/src && make $(platform)

%.o : %.c
	$(call echo,CC,$<)
	@gcc -c $< -o $@ $(compile_flags) -MMD

clean:
	$(call g_rm,$(parser_name).c)
	$(call g_rm,$(parser_name).h)
	$(call g_rm,*.o)
	$(call g_rm,*.d)
	$(call g_rm,*.pyc)
	$(call g_rm,turing)
	$(call g_rm,grammar.output)
	@cd machines && make clean

clean_ext:
	@cd lua-5.3.4/src && make clean


dump_me:
	@echo  "Sources      :" $(sources)
	@echo  "Object files :" $(objs)
	@echo  "Grammar file :" $(grammar_file)
	@echo  "Parser name  :" $(parser_name)
	@echo  "Dep files    :" $(dep_files)
	@echo  "External     :" $(externals)

.PHONY: clean dump_me  examples

-include $(dep_files)
# vim:set noexpandtab:
