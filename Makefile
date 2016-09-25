



grammar:
	@python sabine/HacketGenerator.py


scanner:
	python sabine/scan-compiler-collins.py
	gcc -o collins  test.c sabine/collins-runtime.c test-main.c

tests: test_nfa test_grammar

test_nfa:
	python sabine/test_nfa.py

test_grammar:
	python sabine/test_Grammar.py


clean:
	rm -f test.c
	rm -f test.h
	rm -f test.o
	rm -f collins
	rm -f sabine/*.pyc
 

.PHONY: scanner grammar test_grammar test_nfa tests
