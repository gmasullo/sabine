

grammar:
	python sabine/test_Grammar.py

scanner:
	python sabine/scan-compiler-collins.py
	gcc -o collins  test.c sabine/collins-runtime.c test-main.c

tests:
	python sabine/test_nfa.py

clean:
	rm -f test.c
	rm -f test.h
	rm -f test.o
	rm -f collins
	rm -f sabine/*.pyc
 

.PHONY: scanner grammar
