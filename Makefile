
main_target: show_targets

grammar:
	@python sabine/HacketGenerator.py

gabriel:
	@python sabine/GabrielLoader.py


package:
#python setup.py sdist bdist_wheel
	python setup.py sdist 

turing:
	@cd samples/BanksTuringMachine && make

clean_turing:
	@cd samples/BanksTuringMachine && make clean


banks:
	python sabine/BanksGenerator.py ./samples/BanksNeuNet/neural-network.sg     -r hl -o ./hello
	gcc -o hello hello.c hello-main.c 
  
sqltoy:
	python samples/GabrielSqlToy/sqltoy.py


neural:
	@echo "Building BanksNeuNet"
	@cd samples/BanksNeuNet/ && make

infix:
	@python samples/GabrielInfixCalculator/infix.py

infix-hacket:
	@python samples/HacketInfixCalculator.py

scanner:
	python sabine/scan-compiler-collins.py
	gcc -o collins  test.c sabine/collins-runtime.c test-main.c

tests: test_nfa test_empty_rules test_grammar test_gabriel test_multiple_tokenizers

test_nfa:
	@cd tests && python test_nfa.py

test_grammar:
	@cd tests && python test_Grammar.py

test_gabriel:
	@python tests/test_building_sqltoy.py

test_empty_rules:
	@python  tests/test_Grammar_empty_rules.py  

test_multiple_tokenizers:
	@python  tests/test_hacket_tokenizers.py



show_targets:
	@echo "Available targets:"
	@echo "  - grammar"
	@echo "  - scanner"
	@echo "  - tests"
	@echo "  - test_nfa"
	@echo "  - test_grammar"
	@echo "  - test_gabriel"
	@echo "  - infix - run infix"
	@echo "  - gabriel - run 'small' test on GabrielLoader"
	@echo "  - package - create installable python packages"


clean:
	rm -f test.c
	rm -f test.h
	rm -f test.o
	rm -f collins
	rm -f sabine/*.pyc
 

.PHONY: scanner grammar test_grammar test_gabrieltest_nfa tests clean show_targets main_target infix
.PHONY: test_empty_rules
