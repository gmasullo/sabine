from __future__ import print_function
""",
  Grammar.py is a module to model a grammar.


  Productions must passed in the construction as an array of them:

  [
    production_1,
    production_2,
    ...
    production_n
  ]

  Each production is in turn an arry as follow:


  [ LEFT_TERM, [ RIGHT_TERM_1, RIGHT_TERM_2,....,RIGHT_TERM_3 ] ]


  Production can be added later in the same form.

  Each term must be a string.

"""
from copy import deepcopy, copy
import sys
from collections import Counter


class PDA:
    class Visitor:
        """
          This is the interface to visit a PDA.

          When visited the PDA will call the following
          methods of the visitor (argument noted):

          - start_visit
            - visit_terminals(list_of_terminals)
            - visit_nonterminals(list_of_nonterminals)
            - start_states_visit(n_of_states)
              - visit_state(state)
            - end_states_visit()
          - end_visit
         """

        def __init__(self):
            pass

        def begin_visit(self):
            pass

        def visit_terminals(self, list_of_terminals):
            pass

        def visit_nonterminals(self, list_of_nonterminals):
            pass

        def begin_states_visit(self, n_of_states):
            pass

        def visit_state(self, state_n, state):
            pass

        def end_states_visit(self):
            pass

        def end_visit(self):
            pass

    class ShiftReduceConflict:
        def __init__(self, state, shift, reduce):
            self.state = state
            self.shift = shift
            self.reduce = reduce

        def __str__(self):
            return "shift/reduce conflict on state %d: '%s'/'%s'" % (
                self.state.idx,
                self.shift,
                self.reduce)

    class ReduceReduceConflict:
        def __init__(self, state, reduce_1, reduce_2):
            self.state = state
            self.reduce_1 = reduce_1
            self.reduce_2 = reduce_2

        def __str__(self):
            return "reduce/reduce conflict on state %d: '%s'/'%s'" % (
                self.state.idx,
                self.reduce_1,
                self.reduce_2)

    class State:
        class Shift:
            def __init__(self, symb_name, dest_state_idx, generating_item):
                if not isinstance(dest_state_idx, type(1)):
                    raise TypeError(
                        "Expected integer but received %s" %
                        dest_state_idx)
                self.dest = dest_state_idx
                self.symb = symb_name
                self.generating_item = generating_item

            def __str__(self):
                return "if %s then shift and go to state %d" % (
                    self.symb, self.dest)

            def __repr__(self):
                return "if %s then shift and go to state %d" % (
                    self.symb, self.dest)

            def get_action_name(self):
                return "shift"

        class Goto:
            def __init__(self, symb_name, dest_state_idx, generating_item):
                if not isinstance(dest_state_idx, type(1)):
                    raise TypeError(
                        "Expected integer but received %s" %
                        dest_state_idx)
                self.dest = dest_state_idx
                self.symb = symb_name
                self.generating_item = generating_item

            def __repr__(self):
                return "if %s, then go to state %d" % (self.symb, self.dest)

            def __str__(self):
                return "if %s, then go to state %d" % (self.symb, self.dest)

            def get_action_name(self):
                return "goto"

        class Reduce:
            def __init__(self, symb_name, rule_number, rule_size,
                         reduced_symbol, generating_item, rule_data):
                if not isinstance(rule_number, type(1)):
                    raise TypeError(
                        "Expected integer but received %s" %
                        rule_number)
                self.rule = rule_number
                self.symb = symb_name
                self.reduced_symb = reduced_symbol
                self.rule_size = rule_size
                self.rule_data = rule_data
                self.generating_item = generating_item

            def __str__(self):
                if self.symb is not None:
                    return "if '%s' then reduce using rule %d (%s)" % (
                        self.symb, self.rule, self.reduced_symb)
                else:
                    return "as default reduce using rule %d (%s)" % (
                        self.rule, self.reduced_symb)

            def __repr__(self):
                if self.symb is not None:
                    return "if '%s' then reduce using rule %d (%s)" % (
                        self.symb, self.rule, self.reduced_symb)
                else:
                    return "as default reduce using rule %d (%s)" % (
                        self.rule, self.reduced_symb)

            def get_action_name(self):
                return "reduce"

        class Accept:
            def __init__(self, rule_number):
                self.rule_idx = rule_number

            def __str__(self):
                return "accept rule %d" % self.rule_idx

            def __repr__(self):
                return "accept rule %d" % self.rule_idx

            def get_action_name(self):
                return "accept"

        def __repr__(self):
            return "S:%d" % self.idx

        def __init__(self, idx, items, grammar, trace_creation=False):
            self.idx = idx
            self.core = deepcopy(items)
            self.closure = []
            self.shifts = []
            self.gotos = []
            self.reduces = []
            self.accept = None
            # actions contains shifts, gotos and reduces. indexed by symbol
            self.actions = {}
            self.data_lst = []
            self.default = None

            for item in items:
                data = item.get_data()
                if data is not None:
                    self.data_lst.append(data)

            if trace_creation:
                print("        creating state idx: %d Item: " % idx, items)
            visited = {}
            for item in items:
                cl = grammar.item_closure(item, visited)
                self.closure.extend(cl)
            if trace_creation:
                print("             with closure--> closure ", self.closure)

        def get_next_symbols(self):
            ret = {}
            for item in self.closure:
                symb = item.get_next_symbol()
                if symb in ret:
                    ret[symb].append(item)
                else:
                    ret[symb] = [item]
            return ret

        def __append_to_actions(self, symb, what):
            if symb in self.actions:
                self.actions[symb].append(what)
            else:
                self.actions[symb] = [what]

        def calc_default_action(self, grammar):
            if len(self.reduces) == 0:
                return
            # get the most common rule
            most_common = Counter(
                [reduce.rule for reduce in self.reduces]).most_common(1)
            most_common_rule_idx = most_common[0][0]
            most_common_rule = grammar.productions[most_common_rule_idx]

            rdce = self.Reduce(None,
                               most_common_rule_idx,
                               len(most_common_rule.RH),
                               most_common_rule.LH,
                               None,
                               most_common_rule.data)

            self.default = rdce

            # remove default rule from list of reduces
            self.reduces = [
                k for k in self.reduces if k.rule != most_common_rule_idx]

            # remove the action from actions indexed by symbol
            # please note that we must be called after
            # conflicts resoultion, so for each symbol there will be
            # only an action
            self.actions = {
                    k: v for k, v in self.actions.items()
                    if v[0].get_action_name() != "reduce"
                    or v[0].rule != most_common_rule_idx
            }

        def add_accept(self, symb, rule_number):
            accept = self.Accept(rule_number)
            self.__append_to_actions(symb, accept)
            assert(self.accept is None)
            self.accept = accept

        def add_reduce(self, symb, reducing_rule, rule_size,
                       reduced_symbol, generating_item, rule_data):
            if not isinstance(symb, type("")):
                raise "Symbol should be a string, it is instead '%s'" % symb
            if not isinstance(reducing_rule, type(1)):
                raise "reducing_rule must be int, but is '%s'" % reducing_rule
            rdce = self.Reduce(
                symb,
                reducing_rule,
                rule_size,
                reduced_symbol,
                generating_item,
                rule_data)
            self.reduces.append(rdce)
            self.__append_to_actions(symb, rdce)
            return rdce

        def add_shift(self, symb, next_state, generating_item):
            if not isinstance(symb, type("")):
                raise "Symbol should be a string, it is instead '%s'" % symb
            if not isinstance(next_state, type(1)):
                raise "next_state must be int, but is '%s'" % next_state
            shift = self.Shift(symb, next_state, generating_item)
            self.shifts.append(shift)
            self.__append_to_actions(symb, shift)
            return shift

        def add_goto(self, symb, next_state, generating_item):
            if not isinstance(symb, type("")):
                raise "Symbol should be a string, it is instead '%s'" % symb
            if not isinstance(next_state, type(1)):
                raise "next_state must be int, but is '%s'" % next_state
            goto = self.Goto(symb, next_state, generating_item)
            self.gotos.append(goto)
            self.__append_to_actions(symb, goto)
            return goto

        def describe(self, describe_closure=False,
                     output_stream=None, describe_action=True):
            describe_closure = True
            if output_stream is None:
                output_stream = sys.stdout

            output_stream.write("\nState: %d\n" % self.idx)
            if describe_closure:
                for item in self.closure:
                    output_stream.write("  %s\n" % item)
            else:
                for item in self.core:
                    output_stream.write("  %s\n" % item)

            for symb in self.actions:
                for act_idx in range(len(self.actions[symb])):
                    act = self.actions[symb][act_idx]
                    if act_idx == 0:
                        output_stream.write("     %s\n" % act)
                    else:
                        output_stream.write("     [%s]\n" % act)

            if self.default is not None:
                output_stream.write("     $default: %s\n" % self.default)

            if (len(self.data_lst) > 0 and describe_action):
                output_stream.write("   Actions: %s\n" % self.data_lst)
                for act in self.data_lst:
                    output_stream.write("   - '%s'\n" % act)

    def __hash_items__(self, items):
        ret = ""
        items = sorted(items)
        for t in items:
            ret = ret + "%d:%d_" % (t.prod.idx, t.pos)
        return ret

    def __handle_symbol(self, state, symbol, items,
                        visited_cores, grammar, verbose=False):
        if symbol is None:
            for item in items:
                follow_set = grammar.nonterminals[item.prod.LH].follow_set
                if verbose:
                    print("    follow set: ", follow_set)
                for symb in follow_set:
                    reduce = state.add_reduce(symb, item.idx, len(
                        item.prod.RH), item.prod.LH, item, item.prod.data)
                    if verbose:
                        print("      %s" % reduce)
            return

        if symbol == "$end" and len(
                items) == 1 and items[0].prod.LH == "$accept":
            state.add_accept(symbol, items[0].prod.idx)
            return

        is_terminal = grammar.is_terminal(symbol)
        new_items = []
        for item in items:
            new_item = item.advance()
            new_items.append(new_item)
        new_state = self.new_state(new_items, visited_cores, grammar, verbose)
        if is_terminal:
            tr = state.add_shift(symbol, new_state.idx, items)
        else:
            tr = state.add_goto(symbol, new_state.idx, items)
        if verbose:
            print("      %s" % tr)

    ###################################################################
    # Some note about conflict resolution:
    #
    # - these Grammar and PDA  will be able only to resolve conflict
    #   where for a given symbol there a two actions
    # - if more than two actions are given for a symbol
    #   an exception is throw. not even sure this can happen for
    #   some grammar
    # - resolving a conflict simply means a reordering of
    #   of the list of actions. this imply that the choosen
    #   action after resolution will the first in the list
    # TODO: should be this moved as State method???

    def __resolve_shift_reduce(self, state, symb, shift, reduce, grammar):
        assert(shift.get_action_name() == "shift")
        assert(reduce.get_action_name() == "reduce")

        shift_assoc = grammar.get_symbol_associativity(shift.symb)
        reduce_assoc = grammar.get_production_associativity(reduce.rule)

        if shift_assoc is not None and reduce_assoc is not None:

            assert(isinstance(shift_assoc, type([])) and len(shift_assoc) == 2)
            assert(
                isinstance(
                    reduce_assoc, type(
                        [])) and len(shift_assoc) == 2)

            shift_level = shift_assoc[0]
            reduce_level = reduce_assoc[0]

            if shift_level < reduce_level:
                return [reduce]
            if shift_level > reduce_level:
                return [shift]

            shift_kind = shift_assoc[1]
            reduce_kind = reduce_assoc[1]

            assert(shift_kind == grammar.ASSOC_RITE or shift_kind ==
                   grammar.ASSOC_LEFT)
            assert(shift_kind == reduce_kind)
            if shift_kind == grammar.ASSOC_RITE:
                return [shift]
            return [reduce]

#    print "@SHIFT: ",shift_assoc
#    print "@REDUCE: ",reduce_assoc
#    print "@RULE:",reduce.rule,grammar.rules[3]
#    print "@SYMB:",shift.symb
#    print "---->", grammar.terminal_associativity
#    print "----->",grammar.production_associativity

        self.__add_shift_reduce_conflict(state, shift, reduce)

        # first version always prefer shift
        if self.prefer_reduce:
            return [reduce]
        else:
            return [shift]

    def __resolve_reduce_reduce(
            self, state, symb, reduce_1, reduce_2, grammar):
        assert(reduce_1.get_action_name() == "reduce")
        assert(reduce_2.get_action_name() == "reduce")
        self.__add_reduce_reduce_conflict(state, reduce_1, reduce_2)
        return [reduce_1]

    def __handle_conflicts(self, state, symb, actions, grammar):
        if len(actions) == 2:
            if actions[0].get_action_name() == "shift" and\
               actions[1].get_action_name() == "reduce":
                return self.__resolve_shift_reduce(
                    state, symb, actions[0], actions[1], grammar)
            if actions[0].get_action_name() == "reduce" and\
               actions[1].get_action_name() == "shift":
                return self.__resolve_shift_reduce(
                    state, symb, actions[1], actions[0], grammar)
            if actions[0].get_action_name() == "reduce" and\
               actions[1].get_action_name() == "reduce":
                return self.__resolve_reduce_reduce(
                    state, symb, actions[0], actions[1], grammar)
            print("%s/%s conflict on state %d: '%s' against '%s'" % (
                actions[0].get_action_name(), actions[1].get_action_name(),
                state.idx,
                actions[0], actions[1]))
        elif len(actions) > 1:
            print(
                "Internal incosistency while handling conflicts on state %d" %
                state.idx)
            print("Actions: ", actions)
            state.describe(True)
            assert(False)
        return actions

    def __init__(self, grammar, max_number_of_states=2000,
                 trace_creation=False):
        self.states = []
        self.conflicts = []

        self.terminals = {}
        self.nonterminals = {}
        self.symb_descr = copy(grammar.symb_descr)
        self.used_productions = grammar.productions

        # this is used in shift/reduce conflicts
        #
        # prefer_reduce = False  -> the conflict resolutor will prefer shift
        # prefer_reduce = True  -> the conflict resolutor will prefer reduce
        self.prefer_reduce = False

        # this is used in state actions handling
        #
        # use_default_action =
        #      True -> each state will calculate a 'default' reduce action
        # use_default_action =
        #      False -> each state won't calculate a 'default' reduce action
        #
        # it looks like that without 'default reduce' some
        # grammars cannot be parsed
        # TODO: try to better explain this
        self.use_default_action = True

        for symbol in grammar.symbols:
            if grammar.is_terminal(symbol):
                self.terminals[symbol] = "YES"
            else:
                self.nonterminals[symbol] = "YES"

        starting_prod = grammar.productions[0]
        item = grammar.Item(starting_prod, 0)

        visited = {}
        state = self.new_state([item], visited, grammar, trace_creation)
        idx = 0

        while idx < len(self.states):
            state = self.states[idx]
            n = state.get_next_symbols()
            if trace_creation:
                state.describe(describe_closure=True)
                print("    next possible symbols:", n)

            for symb in n:
                if trace_creation:
                    print("  checking symbol '%s'" % symb)
                items = n[symb]
                self.__handle_symbol(
                    state, symb, items, visited, grammar, trace_creation)
            idx = idx + 1
            if idx >= max_number_of_states:
                raise TypeError(
                    "Grammar too complex (max number of states reached %d)" %
                    max_number_of_states)

        # resolve conflicts
        for state in self.states:
            for symbol in state.actions:
                actions = state.actions[symbol]
                state.actions[symbol] = self.__handle_conflicts(
                    state, symbol, actions, grammar)

        # calculate 'default' action
        if self.use_default_action:
            for state in self.states:
                state.calc_default_action(grammar)

    def __add_shift_reduce_conflict(self, state, shift, reduce):
        conflict = self.ShiftReduceConflict(state, shift, reduce)
        self.conflicts.append(conflict)
        return conflict

    def __add_reduce_reduce_conflict(self, state, reduce_1, reduce_2):
        conflict = self.ReduceReduceConflict(state, reduce_1, reduce_2)
        self.conflicts.append(conflict)
        return conflict

    def get_conflicts(self):
        return self.conflicts

    def get_n_states(self):
        return len(self.states)

    def describe(self, output_stream=None):
        if output_stream is None:
            output_stream = sys.stdout
        output_stream.write(
            "This grammar has %d conflicts\n" % len(
                self.conflicts))
        for conflict in self.conflicts:
            output_stream.write("  %s\n" % conflict)
        for state in self.states:
            state.describe(False, output_stream)

    def __print_input_stack__(self, stack, max_symbols=5):
        print("[ ", end='')
        stop = len(stack) - max_symbols
        if stop < -1:
            stop = -1
        for i in range(len(stack) - 1, stop, -1):
            print("%s " % stack[i], end='')

        print("]")

    def run(self, inputs, max_iterations=1000, trace_run=False):
        if not isinstance(inputs, type([])):
            raise TypeError("Inputs must be an array")
        # validate inputs
        for input in inputs:
            if not isinstance(input, type("")):
                raise TypeError("Each input must be a string")
            if input not in self.terminals:
                raise ValueError("Input '%s' is not a terminal symbol" % input)

        state_stack = [self.states[0]]
        input_stack = []
        input_index = 0
        max_input_index = len(inputs)
        n_iterations = 0
        while True:
            assert(len(state_stack) > 0)
            if input_index >= max_input_index:
                lookahead = "$end"
            else:
                lookahead = inputs[input_index]
            state = state_stack[-1]
            if trace_run:
                print(
                    "[it:%04d] state %d - Lookhaed: '%s'" %
                    (n_iterations, state.idx, lookahead))
                print("  state stack : ", state_stack)
                print("  symbol stack: ", end='')
                self.__print_input_stack__(input_stack)
            if lookahead in state.actions:
                action = state.actions[lookahead][0]
            else:
                if state.default is not None:
                    action = state.default
                else:
                    return [False, "Unexpected '%s' after %d symbols" %
                            (lookahead, input_index)]
            action_name = action.get_action_name()

            if trace_run:
                print("  action: '%s'" % action)

            if action_name == "shift":
                assert(lookahead == action.symb)
                input_stack.append(lookahead)
                # TODO: assert that destination is a valid state
                state_stack.append(self.states[action.dest])
                input_index = input_index + 1
            elif action_name == "reduce":
                n_symb_to_pull = action.rule_size
                symb_to_push = action.reduced_symb
                assert(len(input_stack) >= n_symb_to_pull)
                if n_symb_to_pull > 0:
                    del input_stack[-n_symb_to_pull:]
                    del state_stack[-n_symb_to_pull:]
                input_stack.append(symb_to_push)

                symbol_on_stack = input_stack[-1]
                state = state_stack[-1]

                if symbol_on_stack in state.actions:
                    action = state.actions[symbol_on_stack][0]
                    action_name = action.get_action_name()
                    assert(action_name == "goto")

                    if trace_run:
                        print(
                            "  goto to state %d (with symb '%s')" %
                            (action.dest, symbol_on_stack))

                    state_stack.append(self.states[action.dest])
            elif action_name == "accept":
                assert(len(input_stack) == 1)
                return [True, "Accepted symbol '%s'" % input_stack[0]]
            else:
                assert(False)

            n_iterations = n_iterations + 1
            if n_iterations >= max_iterations:
                print(
                    "Something gone wrong with the grammar:"
                    "too much iterations (%s)" %
                    n_iterations)
                return [False,
                        "Internal limit reached:"
                        "%d iterations reached (limit is %d)" % (
                            n_iterations, max_iterations
                         )]

    def visit(self, visitor):
        visitor.begin_visit()
        visitor.visit_terminals(self.terminals.keys())
        visitor.visit_nonterminals(self.nonterminals.keys())
        visitor.begin_states_visit(len(self.states))
        for state_idx in range(len(self.states)):
            state = self.states[state_idx]
            visitor.visit_state(state_idx, state)
        visitor.end_states_visit(len(self.states))
        visitor.end_visit()

    def new_state(self, core, visited_cores, grammar, trace_creation=False):
        core_hash = self.__hash_items__(core)
        if core_hash in visited_cores:
            return visited_cores[core_hash]
        idx = len(self.states)
        state = self.State(idx, core, grammar, trace_creation)
        visited_cores[core_hash] = state
        self.states.append(state)
        return state


class Grammar:
    ASSOC_RITE = 0
    ASSOC_LEFT = 1

    AUGMENT_START_LABEL = "$start"
    AUGMENT_END_LABEL = "$end"

    class Visitor:
        """
          This is the interface to visit a Grammar.
         """

        def __init__(self):
            pass

        def begin_visit(self):
            pass

        def visit_terminals(self, list_of_terminals):
            pass

        def visit_nonterminals(self, list_of_nonterminals):
            pass

        def visit_precedence(self, prec_list):
            pass

        def begin_production_visit(self, n_of_productions, start_symbol):
            pass

        def visit_production(self, symb, prods):
            pass

        def end_production_visit(self):
            pass

        def end_visit(self):
            pass

    class Item:
        def __init__(self, prod, pos=0):
            if pos > len(prod.RH):
                raise ValueError(
                    "Pos is too high %d, max is %d" %
                    (pos, len(
                        prod.RH)))
            self.prod = prod
            self.pos = pos
            self.idx = prod.idx

        def __lt__(self, other):
            if self.prod < other.prod:
                return True
            if self.prod == other.prod and self.pos < other.pos:
                return True
            return False

        def __cmp__(self, other):
            if self.prod < other.prod:
                return -1
            elif self.prod > other.prod:
                return 1
            elif self.pos < other.pos:
                return -1
            elif self.pos > other.pos:
                return 1
            return 0

        def __str__(self):
            ret = "[%02d]" % self.prod.idx + self.prod.LH + " <="
            for i in range(len(self.prod.RH)):
                if i == self.pos:
                    ret = ret + " ."
                ret = ret + " " + self.prod.RH[i]
            if self.pos == len(self.prod.RH):
                ret = ret + "."
            return ret

        def __repr__(self):
            return "%d:%d" % (self.prod.idx, self.pos)

        def get_follow_set(self, grammar):
            return self.prod.get_follow_set(grammar)

        def advance(self):
            if self.pos >= len(self.prod.RH):
                return None
            return self.__class__(self.prod, self.pos + 1)

        def get_next_symbol(self):
            if self.pos >= len(self.prod.RH):
                return None
            return self.prod.RH[self.pos]

        def get_prev_symbol(self):
            if self.pos == 0:
                return None
            return self.prod.RH[self.pos - 1]

        def get_last_symbol(self):
            return self.prod.RH[-1]

        def get_data(self):
            if self.pos == 0:
                return None
            data = self.prod.get_data_at_pos(self.pos - 1)
            if data is not None:
                return [self.pos, data, self.prod]
            return None

    class Production:
        def __init__(self, idx, LH, RH, RH_data=None, data=None):
            if not isinstance(LH, type("")):
                raise TypeError("Left-hand production is malformed '%s'" % RH)
            if not isinstance(RH, type([])):
                raise TypeError("Right-hand production is malformed '%s'" % RH)
            self.LH = LH
            self.RH = RH
            self.RH_data = RH_data
            self.idx = idx
            self.data = data

        def __lt__(self, other):
            if self.idx < other.idx:
                return True
            return False

        def get_data_at_pos(self, pos):
            if self.RH_data is None:
                return None
            if pos >= len(self.RH) - 1 or pos < 0:
                return None
            return self.RH_data[pos]

        def get_follow_set(self, grammar):
            last_symbol = self.RH[-1]
            return grammar.symbols[last_symbol].follow_set

        def __str__(self):
            ret = "[%02d] " % self.idx + self.LH + " :="
            for s in self.RH:
                if len(s) > 1:
                    ret = ret + " " + s
                else:
                    ret = ret + " '" + s + "'"
            return ret

    class Symbol:
        def __init__(self, name):
            # rules in which the symbol appears in LH
            # this is not empty only for no terminal
            self.name = name
            self.defining_productions = {}
            self.referring_productions = {}
            self.first_set = {}
            self.follow_set = {}
            self.nullable = False

        def set_nullable(self):
            self.nullable = True

        def add_symbols_to_first_set(self, symbols):
            if isinstance(symbols, type({})):
                len_1 = len(self.first_set)
                self.first_set.update(symbols)
                return len_1 != len(self.first_set)
#        cl = False
#        for symbol in symbols:
#          cl = self.add_symbols_to_first_set(symbol) or cl
#        return cl
            symb = symbols
            if not isinstance(symb, type("")):
                raise TypeError(
                    "Symbol passed is not a string, it is '%s'" %
                    (symb))
            if symb in self.first_set:
                return False
            self.first_set[symb] = "YES"
            return True

        def add_symbols_to_follow_set(self, symbols):
            if isinstance(symbols, type({})):
                len_1 = len(self.follow_set)
                self.follow_set.update(symbols)
                return len_1 != len(self.follow_set)
            symb = symbols
            if not isinstance(symb, type("")):
                raise TypeError(
                    "Symbol passed is not a string, it is '%s'" %
                    (symb))
            if symb in self.follow_set:
                return False
            self.follow_set[symb] = "YES"
            return True

        def is_terminal(self):
            return len(self.defining_productions) == 0

        def add_defining_production(self, idx):
            self.defining_productions[idx] = "YES"

        def add_referring_production(self, idx):
            self.referring_productions[idx] = "YES"

        def __str__(self):
            if len(self.name) == 1:
                ret = "'%s'" % self.name
            else:
                ret = "%s" % self.name
            if self.defining_productions or \
               self.referring_productions:
                ret = ret + " ("
                if self.defining_productions:
                    ret = ret + " LHs:"
                    for prod in self.defining_productions:
                        ret = ret + " %d" % prod
                if self.referring_productions:
                    ret = ret + " RHs: "
                    for prod in self.referring_productions:
                        ret = ret + " %d" % prod
                ret = ret + " )"
            return ret

    def __init__(self, name, productions, associativity=None,
                 rule_assoc=None, start_symbol=None, symb_descr=None):
        if not isinstance(productions, type([])):
            raise TypeError("Passed productions is not an array")
        if len(productions) == 0:
            raise TypeError("Productions is empty")

        self.name = name
        self.symbols = {}
        self.productions = []
        self.symb_descr = copy(symb_descr)
        self.start_symbol = start_symbol

        # the following structures are only for
        # "browsing purposes".
        # terminals won't never have "$end" and nonterminals "$start" neither
        # prods_per_symb won't contain the production $start : start_symbol
        # $end
        self.terminals = {}
        self.nonterminals = {}
        self.prods_per_symb = {}
        self.associativity = deepcopy(associativity)
        self.rule_assoc = deepcopy(rule_assoc)

        for prod in productions:
            self.add_production(prod)

        self.__populate_symbol_indices__()

        self.terminal_associativity = {}
        self.production_associativity = []
        self.calculate_first_and_follow_sets()

        if associativity is not None:
            self.__assign_associativity(associativity, rule_assoc)

        if self.start_symbol is not None and \
           not self.is_terminal(self.start_symbol):
            prod = self.Production(0, "$accept", [self.start_symbol, "$end"])
            self.productions[0] = prod
        self.start_symbol = self.productions[0].RH[0]

    def __populate_symbol_indices__(self):
        for symb_label in self.symbols:
            symbol = self.symbols[symb_label]
            if symb_label == Grammar.AUGMENT_START_LABEL or\
               symb_label == Grammar.AUGMENT_END_LABEL:
                pass
            elif symbol.is_terminal():
                self.terminals[symb_label] = symbol
            else:
                self.nonterminals[symb_label] = symbol

    def __assign_associativity(self, list_of_assoc, rule_assoc):
        """
          Associativity of terminals can be given as
          array of the following tuples:

          [ <ASSOC_TYPE>, [ symbol, symbol, ...., symbol ] ]

          ASSOC_TYPE can be ASSOC_RITE either ASSOC_LEFT

          symbol can only be a terminal symbol

          rules get associativity according to the following rules:
            - if they're index is in rule_assoc dictionary, they get assoc from
              the symbol in the dictionary
            - the right most symbol that has associativity
            - no associativity

        """
        if not isinstance(list_of_assoc, type([])):
            raise TypeError("list_of_assoc must an array")

        for element_idx in range(len(list_of_assoc)):
            element = list_of_assoc[element_idx]
            if not isinstance(element, type([])):
                raise TypeError("elements in list_of_assoc must an array")
            if len(element) != 2:
                raise TypeError("len of elements must be 2")
            if element[0] != self.ASSOC_RITE and element[0] != self.ASSOC_LEFT:
                raise TypeError(
                    "First element can be only ASSOC_RITE either ASSOC_LEFT")
            tpe = element[0]
            level = len(list_of_assoc) - element_idx
            for symbol in element[1]:
                if symbol in self.symbols and not self.is_terminal(symbol):
                    raise ValueError("Symbol must terminal (%s)" % symbol)
                if symbol in self.terminal_associativity:
                    raise ValueError(
                        "Symbol has already an associativity set (%s)" %
                        symbol)
                self.terminal_associativity[symbol] = [level, tpe]

            # now calc productions associativity level
        for prod_idx in range(len(self.productions)):
            prod = self.productions[prod_idx]
            level = None
            if rule_assoc is not None:
                if prod_idx in rule_assoc:
                    symb = rule_assoc[prod_idx]
                    level = self.get_symbol_associativity(symb)

            if level is None:
                for symb in prod.RH:
                    if self.is_terminal(symb):
                        level = self.get_symbol_associativity(symb)
            self.production_associativity.append(level)

    def visit(self, visitor):
        visitor.begin_visit()

        visitor.visit_terminals(self.terminals.values())
        visitor.visit_nonterminals(self.nonterminals.values())
        if self.associativity is not None:
            visitor.visit_precedence(self.associativity)
        else:
            visitor.visit_precedence([])

        visitor.begin_production_visit(
            len(self.productions), self.start_symbol)

        for symb in self.prods_per_symb:
            prod = self.prods_per_symb[symb]
            visitor.visit_production(symb, prod)

        visitor.end_production_visit()

        visitor.end_visit()

    def get_symbol_associativity(self, symb):
        if not isinstance(symb, type("")):
            raise TypeError("Symbol  must be a string")
        if symb in self.terminal_associativity:
            return self.terminal_associativity[symb]
        return None

    def get_production_associativity(self, prod_id):
        if not isinstance(prod_id, type(1)):
            raise TypeError("Production id must be an integer")
        if len(self.production_associativity) == 0:
            return None
        if prod_id < 0 or prod_id >= len(self.production_associativity):
            raise TypeError("Invalid production id (%d)" % prod_id)
        return self.production_associativity[prod_id]

    def get_symbol(self, name):
        if name not in self.symbols:
            return None
        return self.symbols[name]

    def add_symbol(self, name):
        if name not in self.symbols:
            symb = self.Symbol(name)
            self.symbols[name] = symb
        else:
            symb = self.symbols[name]
        return symb

    def is_terminal(self, name):
        if name not in self.symbols:
            raise ValueError("Symbol '%s' is not defined" % name)
        return self.symbols[name].is_terminal()

    def add_production(self, prod):
        if not isinstance(prod, type([])) or\
           (len(prod) != 2 and len(prod) != 3) or\
           not isinstance(prod[1], type([])) or\
           not isinstance(prod[0], type("")):
            raise TypeError("Production is not wellformed: %s" % prod)

        LH = prod[0]
        # RH = prod[1]

        RH = []
        RH_data = []
        for e in prod[1]:
            if isinstance(e, type("")):
                RH.append(e)
                RH_data.append(None)
            elif isinstance(e, type([])) and len(e) == 2 and isinstance(e[0], type("")):  # noqa: E501
                RH.append(e[0])
                RH_data.append(e[1])
            else:
                raise TypeError("Production is not wellformed: %s" % prod[1])

        if len(prod) == 3:
            rule_data = prod[2]
        else:
            rule_data = None

        if len(self.productions) == 0:
            prod = self.Production(0, "$accept", [LH, "$end"])
            symb = self.add_symbol("$accept")
            symb.add_defining_production(0)
            symb = self.add_symbol("$end")
            symb.add_referring_production(0)
            self.productions.append(prod)

        prod_idx = len(self.productions)
        prod = self.Production(prod_idx, LH, RH, RH_data, rule_data)
        self.productions.append(prod)

        symb = self.add_symbol(LH)
        symb.add_defining_production(prod_idx)
        if len(RH) == 0:
            symb.set_nullable()

        if symb in self.prods_per_symb:
            self.prods_per_symb[symb].append(prod)
        else:
            self.prods_per_symb[symb] = [prod]

        for rh in RH:
            symb = self.add_symbol(rh)
            symb.add_referring_production(prod_idx)

    def get_production(self, prod_idx):
        if prod_idx < 0 or prod_idx >= len(self.productions):
            raise ValueError("Invalid production index: %d" % prod_idx)
        return self.productions[prod_idx]

    def calculate_first_and_follow_sets(self):
        # calculate first sets
        for symb in self.symbols:
            if self.is_terminal(symb):
                self.symbols[symb].add_symbols_to_first_set(symb)

        need_to_iterate = True
        while need_to_iterate:
            need_to_iterate = False
            for prod in self.productions:
                if len(prod.RH) == 0:
                    continue
                lsymb = prod.LH
                again = True
                idx = 0
                while again and idx < len(prod.RH):
                    again = False
                    rsymb = prod.RH[idx]
                    if lsymb == rsymb:
                        continue
                    r_first_set = self.symbols[rsymb].first_set
                    need_to_iterate = need_to_iterate or \
                        self.symbols[lsymb].add_symbols_to_first_set(
                            r_first_set)
                    if self.symbols[rsymb].nullable:
                        idx = idx + 1
                        again = True

        # follow set
        need_to_iterate = True
        for prod in self.productions:
            for idx in range(len(prod.RH) - 1):
                symb = prod.RH[idx]
                if self.is_terminal(symb):
                    continue

                nidx = idx + 1
                while nidx < len(prod.RH):
                    nsymb = prod.RH[nidx]
                    res = self.symbols[symb].add_symbols_to_follow_set(
                        self.symbols[nsymb].first_set)
                    need_to_iterate = need_to_iterate or res

                    if not self.symbols[nsymb].nullable:
                        break
                    nidx = nidx + 1

        need_to_iterate = True
        while need_to_iterate:
            need_to_iterate = False
            for prod in self.productions:
                if len(prod.RH) == 0:
                    continue

                nidx = 1
                while nidx <= len(prod.RH):
                    symb = prod.RH[-nidx]
                    need_to_iterate = need_to_iterate or \
                        self.symbols[symb].add_symbols_to_follow_set(
                            self.symbols[prod.LH].follow_set)
                    if not self.symbols[symb].nullable:
                        break
                    nidx = nidx + 1

    def item_closure(self, item, visited):
        closure = [item]

        idx = 0
        while idx < len(closure):
            item = closure[idx]
            symbol = self.get_symbol(item.get_next_symbol())
            if symbol is not None:
                if symbol not in visited:
                    visited[symbol] = "YES"
                    for prod_idx in symbol.defining_productions:
                        prod = self.get_production(prod_idx)
                        closure.append(self.Item(prod))
            idx = idx + 1

        return closure

    def describe(self, output_stream=None):
        if output_stream is None:
            output_stream = sys.stdout
        output_stream.write("Terminal Symbols:\n")
        for symb_name in self.symbols:
            symb = self.symbols[symb_name]
            if symb.is_terminal():
                output_stream.write("  %s\n" % symb)

        output_stream.write("Nonterminal Symbols:\n")
        for symb_name in self.symbols:
            symb = self.symbols[symb_name]
            if not symb.is_terminal():
                output_stream.write("  %s\n" % symb)
                output_stream.write(
                    "    follow set: %s" %
                    symb.follow_set.keys())
                output_stream.write(
                    "    first set: %s" %
                    symb.first_set.keys())
                if symb.nullable:
                    output_stream.write(" - NULLABLE\n")
                else:
                    output_stream.write("\n")

        output_stream.write("Rules:\n")
        for prod in self.productions:
            output_stream.write("  %s\n" % (prod))
