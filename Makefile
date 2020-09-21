PYTHON=python

main_target: show_targets

grammar:
	@$(PYTHON) sabine/HacketGenerator.py

#test_gabriel:
#	@$(PYTHON) sabine/GabrielLoader.py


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

infix-gabriel:
	@$(PYTHON) samples/GabrielInfixCalculator/infix.py

infix-hacket:
	@$(PYTHON) samples/HacketInfixCalculator.py

scanner:
	$(PYTHON) sabine/scan-compiler-collins.py
	gcc -o collins  test.c sabine/collins-runtime.c test-main.c

lint:
	@flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics > /dev/null && echo "✅✅✅✅✅✅✅✅✅✅✅\n✅✅✅ All good ✅✅✅\n✅✅✅✅✅✅✅✅✅✅✅"

tests:
	@pytest

test_nfa:
	@pytest tests/test_nfa.py -v

test_grammar:
	@pytest tests/test_grammar.py -v

test_gabriel:
	@pytest tests/test_gabriel.py -v

test_empty_rules:
	@pytest  tests/test_grammar_empty_rules.py   -v

test_multiple_tokenizers:
	@pytest  tests/test_hacket_tokenizers.py -v

test_banks:
	@pytest  tests/test_banks.py -v -s

test_e2e_package:
	@bash tests/shell-scripts/test-package.sh

publish: package
	@twine upload -r testpypi dist/sabine-$$(python -m sabine).tar.gz

show_targets:
	@echo "Available targets:"
	@echo 
	@echo "Tests:"
	@echo "    tests                     : Run all the tests"
	@echo "    test_nfa                  : Run only nfa/dfa tests"
	@echo "    test_grammar              : Run only grammar tests"
	@echo "    test_gabriel              : Test only Gabriel loader"
	@echo "    test_empty_rules          : Test only Gabriel 'empty rules' feature"
	@echo "    test_multiple_tokenizers  : Test Gabriel with multiple tokenizers"
	@echo "    test_banks                : Test Banks generator"
	@echo 
	@echo "    test_e2e_package          : Run a small test using the real package "
	@echo "                                Reason for having this target (and not using tox) is"
	@echo "                                that with tox i was not able to reproduce the problem"
	@echo "                                of missing BanksRunTime files in the package"
	@echo 
	@echo "Samples:"
	@echo "    infix-hacket              : Run sample 'infix' with hackeet loader"
	@echo "    infix-gabriel             : Run sample 'infix' with hackeet loader"
	@echo 
	@echo "Packaging:"
	@echo "    package                   : Create installable $(PYTHON) packages"
	@echo "    publish                   : Publish a packet to testpi (you have to add username,password in ~/.pypirc file)"
	@echo 
	@echo "Linting:"
	@echo "    lint                      : Run flake8 to lint the project (with same args as github)\n"
	@echo 


clean:
	rm -f test.c
	rm -f test.h
	rm -f test.o
	rm -f collins
	rm -f sabine/*.pyc
 

.PHONY: scanner grammar test_gabriel test_grammar test_gabrieltest_nfa tests clean show_targets main_target infix-hacket infix-gabriel
.PHONY: test_empty_rules publish flake8
