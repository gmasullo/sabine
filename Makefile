

scanner:
	python scanner/scan-compiler.py
	gcc -c test.c

tests:
	python scanner/test_nfa.py

clean:
	rm -f test.c
	rm -f test.o

.PHONY: scanner
