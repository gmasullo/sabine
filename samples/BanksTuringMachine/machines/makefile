c64: c64.turing

define echo
	@GREEN='\033[0;31m';NC='\033[0m';printf "[$${GREEN}%-3s$${NC}] %s\n" "$(1)" "$(2)"
endef

define g_rm
	$(call echo,RM,$1)
	@rm -f $1
endef

all: c64.turing

c64.turing: extract-opcodes.py opcodes-operation.txt
	$(call echo,PY,$^)
	@python extract-opcodes.py
	../turing -n c64.turing


clean:
	$(call g_rm,c64.turing)
