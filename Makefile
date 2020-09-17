PYTHON=python2.7

main_target: show_targets

grammar:
	@$(PYTHON) sabine/HacketGenerator.py

gabriel:
	@$(PYTHON) sabine/GabrielLoader.py


package:
#$(PYTHON) setup.py sdist bdist_wheel
	$(PYTHON) setup.py sdist 

turing:
	@cd samples/BanksTuringMachine && make

clean_turing:
	@cd samples/BanksTuringMachine && make clean


banks:
	$(PYTHON) sabine/BanksGenerator.py ./samples/BanksNeuNet/neural-network.sg     -r hl -o ./hello
	gcc -o hello hello.c hello-main.c 
  
sqltoy:
	$(PYTHON) samples/GabrielSqlToy/sqltoy.py


neural:
	@echo "Building BanksNeuNet"
	@cd samples/BanksNeuNet/ && make

infix:
	@$(PYTHON) samples/GabrielInfixCalculator/infix.py

infix-hacket:
	@$(PYTHON) samples/HacketInfixCalculator.py

scanner:
	$(PYTHON) sabine/scan-compiler-collins.py
	gcc -o collins  test.c sabine/collins-runtime.c test-main.c

tests: test_nfa test_empty_rules test_grammar test_gabriel test_multiple_tokenizers


test_nfa:
	@cd tests && $(PYTHON) test_nfa.py

test_grammar:
	@cd tests && $(PYTHON) test_Grammar.py

test_gabriel:
	@$(PYTHON) tests/test_building_sqltoy.py

test_empty_rules:
	@$(PYTHON)  tests/test_Grammar_empty_rules.py  

test_multiple_tokenizers:
	@$(PYTHON)  tests/test_hacket_tokenizers.py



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
	@echo "  - package - create installable $(PYTHON) packages"


clean:
	rm -f test.c
	rm -f test.h
	rm -f test.o
	rm -f collins
	rm -f sabine/*.pyc
 

.PHONY: scanner grammar test_grammar test_gabrieltest_nfa tests clean show_targets main_target infix
.PHONY: test_empty_rules
