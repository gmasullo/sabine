

scanner:
	python scanner/scan-compiler-collins.py
	gcc -o collins  test.c scanner/collins-runtime.c

tests:
	python scanner/test_nfa.py

clean:
	rm -f test.c
	rm -f test.o
	rm -f collins

.PHONY: scanner
