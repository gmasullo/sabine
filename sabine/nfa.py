from __future__ import print_function
from copy import deepcopy


class Visitor:
    def __init__(self):
        pass

    def init_visits(self, nfa):
        pass

    def deinit_visits(self, nfa):
        pass

    def begin_visit(self, nfa, visit_n):
        pass

    def end_visit(self, nfa, visit_n):
        return False

    def visit_state(self, nfa, state_n, state):
        pass


class GraphVizVisitor(Visitor):
    def __init__(self, output_filename, options={}):
        Visitor.__init__(self)
        self.options = options
        self.filename = output_filename
        self.file = None
        self.stage = None
        self.stage_STATES_OPTIONS = 0
        self.stage_STATES_TRANSITIONS = 1

    def init_visits(self, nfa):
        self.file = open(self.filename, "w")
        self.file.write("digraph {\n")
        self.file.write("  graph [ rankdir=LR ]\n")

    def deinit_visits(self, nfa):
        self.file.write("}\n")
        self.file.close()

    def begin_visit(self, nfa, visit_n):
        self.stage = visit_n
        if self.stage == self.stage_STATES_OPTIONS:
            print("Generating states options")
            self.file.write("  {\n")
        elif self.stage == self.stage_STATES_TRANSITIONS:
            print("Generating states transitions")
        return False

    def end_visit(self, nfa, visit_n):
        if self.stage == self.stage_STATES_OPTIONS:
            self.file.write("  }\n")
            return True
        return False

    def __generate_state_transitions__(self, state_n, state):
        inputs = state.get_inputs()
        for inp in inputs:
            dest_states = state.get_destinations(inp)
            for dest_state in dest_states:
                row = " %d -> %d[label=\"%s\"];\n" % (
                    state_n, dest_state, state.input_to_string(inp))
                self.file.write(row)

    def __generate_state_option__(self, state_n, state):
        if state.is_accepting:
            self.file.write("    %d [shape=doublecircle]\n" % state_n)
        else:
            self.file.write("    %d [shape=circle]\n" % state_n)

    def visit_state(self, nfa, state_n, state):
        if self.stage == self.stage_STATES_OPTIONS:
            self.__generate_state_option__(state_n, state)
        elif self.stage == self.stage_STATES_TRANSITIONS:
            self.__generate_state_transitions__(state_n, state)


class DescribingVisitor(Visitor):
    def __init__(self):
        Visitor.__init__(self)

    def begin_visit(self, nfa, visit_n):
        print("** NFA with %d states" % nfa.get_number_of_states())

    def end_visit(self, nfa, visit_n):
        return False

    def visit_state(self, nfa, state_n, state):
        data = state.get_data()
        print(" state_%d," % (state_n), end='')
        if state.is_accepting:
            print("accepting,", end='')
        print("data: [%s]" % (data))
        inputs = state.get_inputs()
        if inputs:
            for inp in inputs:
                st = state.input_to_string(inp)
                dest_states = state.get_destinations(inp)
                if len(dest_states) != 0:
                    for dest_state in dest_states:
                        print("    %s -> state_%d" % (st, dest_state))
        else:
            print("    SINK")


class NFA:

    class InputSet:
        EPSILON = -1

    class State:
        def __init__(self):
            self.transitions = {}
            self.is_accepting = False
            self.data = None

        def input_to_string(self, inp):
            if not isinstance(inp, type(1)):
                raise TypeError(inp)
            if inp == NFA.InputSet.EPSILON:
                return "eps"
            elif inp > 0:
                return "'%c'" % chr(inp)
            else:
                raise ValueError(inp)

        def __translate_input__(self, inp):
            if isinstance(inp, type(1)):
                return inp
            if isinstance(inp, type("a")):
                if len(inp) != 1:
                    raise ValueError("String is longer than 1 char '%s'" % inp)
                return ord(inp)
            raise TypeError(inp)

        def clone(self, offset=0):
            state = deepcopy(self)
            state.apply_offset(offset)
            return state

        def add_transition(self, inp, next_state):
            if not isinstance(next_state, type(1)):
                raise TypeError(next_state)
            inp = self.__translate_input__(inp)
            # TODO: implement characters set (removing the following assert)
            assert(inp >= NFA.InputSet.EPSILON)

            if inp in self.transitions:
                d = self.transitions[inp]
            else:
                d = {}
                self.transitions[inp] = d
            d[next_state] = "YES"

        def set_accepting(self, data):
            self.is_accepting = True
            self.data = data

        def reset_accepting(self):
            self.is_accepting = False

        def apply_offset(self, offset):
            for inp in self.transitions:
                dest_states = self.transitions[inp]
                new_dest_states = {}
                for dst in dest_states:
                    new_dest_states[dst + offset] = "YES"
                self.transitions[inp] = new_dest_states

        def get_inputs(self):
            return list(self.transitions.keys())

        def get_destinations(self, inp_):
            inp = self.__translate_input__(inp_)
            if inp in self.transitions:
                return self.transitions[inp].keys()
            return []

        def get_data(self):
            return self.data

    def __init__(self, kind):
        self.kind = kind
        self.first_state_offset = 0
        self.states = []
        self.descr = None

    def __repr__(self):
        if self.descr is None:
            return self.kind
        else:
            return self.descr

    def __str__(self):
        if self.descr is None:
            return self.kind
        else:
            return self.descr

    def __validate_state_idx__(self, idx):
        if idx < 0 or idx >= len(self.states):
            raise ValueError(idx)

    def get_number_of_states(self):
        return len(self.states)

    def run(self, input_string, trace_execution=False,
            consume_all_input=True, start_idx=0):
        """
          Run the NFA against the input_string.

          returns an array. the first element is True/False, if the input is
          accpeted or not.  if the input is not accepted the 2nd element is
          an empty list.
          if the input is accepted the are three more elements:

              - an array of data associate with accepting states
              - an array of states in which the input has been accepted
              - the string matched

        """
        if not isinstance(input_string, type("")):
            raise TypeError(input_string)

        if (start_idx >= len(input_string)
                or start_idx < 0) and input_string != "":
            raise ValueError(
                "Invalid index %d (range is 0..%d)" %
                (start_idx, len(input_string) - 1))

        idx = 0
        current_state = self.get_epsilon_closure(idx)
        matched_input = ""

        for ch_idx in range(start_idx, len(input_string)):
            ch = input_string[ch_idx]
            if trace_execution:
                print(
                    "Current state: %s, Current Input: '%s' going to " %
                    (current_state, ch), end='')
            destinations = self.get_epsilon_closure(
                self.get_destinations(current_state, ord(ch)))
            if trace_execution:
                print(destinations)
            if not destinations:
                if consume_all_input:  # and len(input_string)-1 != ch_idx:
                    return [False, []]
                ret = self.are_accepting(current_state)
                ret.append(matched_input)
                return ret
            current_state = destinations
            matched_input = matched_input + ch

        ret = self.are_accepting(current_state)
        ret.append(matched_input)
        return ret

    def get_epsilon_closure(self, idx):
        closure = []
        visited = {}
        if isinstance(idx, type(1)):
            to_visit = [idx]
        elif isinstance(idx, type([])):
            to_visit = idx
        else:
            raise TypeError(idx)

        while to_visit:
            idx = to_visit.pop()
            self.__validate_state_idx__(idx)
            if idx not in visited:
                closure.append(idx)
                visited[idx] = "YES"
                states = self.states[idx].get_destinations(
                    NFA.InputSet.EPSILON)
                for i in states:
                    to_visit.append(i)

        return sorted(closure)

    def get_all_inputs(self, list_of_idx):
        inputs = {}
        for idx in list_of_idx:
            self.__validate_state_idx__(idx)
            iii = self.states[idx].get_inputs()
            for i in iii:
                inputs[i] = "YEZ"
        return list(inputs.keys())

    def get_destinations(self, list_of_idx, inp):
        if not isinstance(list_of_idx, type([])):
            raise TypeError
        dests = {}
        for idx in list_of_idx:
            self.__validate_state_idx__(idx)
            dds = self.states[idx].get_destinations(inp)
            for dd in dds:
                dests[dd] = "YEZ"
        return list(dests.keys())

    def are_accepting(self, list_of_idx):
        if not isinstance(list_of_idx, type([])):
            raise TypeError

        accept = False
        data = []
        states = []
        for idx in list_of_idx:
            self.__validate_state_idx__(idx)
            if self.states[idx].is_accepting:
                accept = True
                data.append(self.states[idx].data)
                states.append(idx)

        accept = len(states) > 0
        return [accept, data, states]

    def add_state(self, state):
        state_id = len(self.states)
        self.states.append(state)
        return state_id

    def get_states(self):
        return self.states

    def visit(self, visitor):
        visitor.init_visits(self)

        done = False
        visit_number = 0
        while not done:
            visitor.begin_visit(self, visit_number)
            for state_idx in range(len(self.states)):
                state = self.states[state_idx]
                visitor.visit_state(self, state_idx, state)

            done = not visitor.end_visit(self, visit_number)
            visit_number = visit_number + 1

        visitor.deinit_visits(self)

    @classmethod
    def __from_to_string_to_nfa(cls, inp):
        if isinstance(inp, type("")):
            if len(inp) == 0:
                raise ValueError(inp)
            elif len(inp) == 1:
                return cls.i(inp)
            else:
                return cls.s(inp)
        if isinstance(inp, cls):
            return inp
        raise TypeError(
            "Supplied value is not an NFA either a string: '%s'" %
            inp)

    @classmethod
    def alpha(cls):
        return NFA.chars_set([["a", "z"], ["A", "Z"]])

    @classmethod
    def alnum(cls, accept_data=None):
        return NFA.chars_set([["a", "z"], ["A", "Z"], ["0", "9"]], accept_data)

    @classmethod
    def digit(cls, accept_data=None):
        return NFA.chars_set([["0", "9"]], accept_data)

    @classmethod
    def blank(cls, accept_data=None):
        return NFA.chars_set([" ", "\t"], accept_data)

    @classmethod
    def lower(cls, accept_data=None):
        return NFA.chars_set([["a", "z"]], accept_data)

    @classmethod
    def upper(cls, accept_data=None):
        return NFA.chars_set([["A", "Z"]], accept_data)

    @classmethod
    def punct(cls, accept_data=None):
        return NFA.chars_set([
            "!", "\"", "#", "$", "%", "&", "'", "(", ")", "*", "+",
            ",", "-", ".", "/", ":", ";", "<", "=", ">", "?", "@",
            "[", "\\", "]", "^", "_", "`", "{", "|", "}", "~"], accept_data)

    @classmethod
    def xdigit(cls, accept_data=None):
        return NFA.chars_set([["0", "9"], ["a", "f"], ["A", "F"]], accept_data)

    @classmethod
    def odigit(cls, accept_data=None):
        return NFA.chars_set([["0", "7"]], accept_data)

    @classmethod
    def space(cls, accept_data=None):
        return NFA.chars_set([" ", "\t", "\n", "\v", "\f", "\r"], accept_data)

    @classmethod
    def _print(cls, accept_data=None):
        return NFA.chars_set([
            ["A", "Z"],
            ["a", "z"],
            ["0", "9"],
            "!", "\"", "#", "$", "%", "&", "'", "(", ")", "*", "+",
            ",", "-", ".", "/", ":", ";", "<", "=", ">", "?", "@",
            "[", "\\", "]", "^", "_", "`", "{", "|", "}", "~"], accept_data)

    @classmethod
    def c_identifier(cls, accepting_action=None):
        return NFA.sequence([
            NFA.chars_set([["a", "z"], ["A", "Z"], "_"]),
            NFA.star(NFA.chars_set(
                [["a", "z"], ["A", "Z"], ["0", "9"], "_"]
            ))],
            accepting_action)

    @classmethod
    def i(cls, inp, accept_action=None):
        return cls.single_input(inp, accept_action)

    @classmethod
    def s(cls, inp, accept_action=None):
        return cls.string(inp, accept_action)

    @classmethod
    def ic(cls, inp, accept_action=None):
        return cls.ic_string(inp, accept_action)

    @classmethod
    def single_input(cls, inp, accept_action=None):
        nfa = NFA("single_input")
        state = NFA.State()
        state.add_transition(inp, 1)
        nfa.add_state(state)
        state = NFA.State()
        state.set_accepting(accept_action)
        assert(nfa.add_state(state) == 1)
        nfa.descr = "'%s'" % cls
        return nfa

    @classmethod
    def chars_set(cls, sets, accept_action=None):

        nfa = NFA("chars_set")
        state_0 = NFA.State()
        nfa.add_state(state_0)

        nfa.descr = "["

        state_1 = NFA.State()
        nfa.add_state(state_1)
        state_1.set_accepting(accept_action)

        for ss in sets:
            s = ss
            if isinstance(s, type("")) and len(s) == 1:
                s = [s, s]
                nfa.descr = nfa.descr + "'%s'" % s
            else:
                if not isinstance(s, type([])):
                    raise TypeError("Expected array, got '%s' instead" % s)
                if len(s) != 2:
                    raise ValueError(s)
                nfa.descr = nfa.descr + "'%s'..'%s'" % (s[0], s[1])
            first_c = s[0]
            last_c = s[1]
            if not isinstance(first_c, type("")):
                raise TypeError("First char is not a string")
            if not isinstance(last_c, type("")):
                raise TypeError(last_c)
            if len(first_c) != 1:
                raise ValueError
            if len(last_c) != 1:
                raise ValueError
            for ch in range(ord(first_c), ord(last_c) + 1):
                state_0.add_transition(ch, 1)

        nfa.descr = nfa.descr + "]"

        return nfa

    @classmethod
    def string(cls, string, accept_action=None):
        if not isinstance(string, type("")):
            raise TypeError("Expected a string but got '%s'" % string)
        nfa = NFA("string")
        state = NFA.State()
        nfa.add_state(state)
        new_state_idx = 1
        for ch in string:
            new_state = NFA.State()
            state.add_transition(ch, new_state_idx)
            assert(nfa.add_state(new_state) == new_state_idx)
            new_state_idx = new_state_idx + 1
            state = new_state
        state.set_accepting(accept_action)
        nfa.descr = "\"" + string + "\""
        return nfa

    @classmethod
    def ic_string(cls, string, accept_action=None):
        if not isinstance(string, type("")):
            raise TypeError("Expected a string but got '%s'" % string)
        nfa = NFA("string")
        state = NFA.State()
        nfa.add_state(state)
        new_state_idx = 1
        for ch in string:
            new_state = NFA.State()
            state.add_transition(ch, new_state_idx)
            ord_ch = ord(ch)

            if ord_ch >= ord('a') and ord_ch <= ord('z'):
                ch = chr(ord_ch - ord('a') + ord('A'))
                state.add_transition(ch, new_state_idx)
            elif ord_ch >= ord('A') and ord_ch <= ord('Z'):
                ch = chr(ord_ch - ord('A') + ord('a'))
                state.add_transition(ch, new_state_idx)
            assert(nfa.add_state(new_state) == new_state_idx)
            new_state_idx = new_state_idx + 1
            state = new_state

        state.set_accepting(accept_action)
        nfa.descr = "\"" + string + "\""
        return nfa

    @classmethod
    def sequence(cls, children, accept_action=None):
        nfa = NFA("sequence")
        first = True
        if len(children) == 1:
            nfa.descr = ""
        else:
            nfa.descr = "("
        for child_nfa in children:
            child_nfa = cls.__from_to_string_to_nfa(child_nfa)
            if not isinstance(child_nfa, NFA):
                raise TypeError(child_nfa)
            if first:
                first = False
                nfa.descr = nfa.descr + "%s" % child_nfa.descr
            else:
                nfa.descr = nfa.descr + " %s" % child_nfa.descr

            base_idx = nfa.get_number_of_states()
            states = child_nfa.get_states()
            sink_states = []
            for org_states in states:
                state = org_states.clone(base_idx)
                if state.is_accepting:
                    sink_states.append(state)
                state.reset_accepting()
                nfa.add_state(state)

            for state in sink_states:
                state.add_transition(
                    NFA.InputSet.EPSILON,
                    nfa.get_number_of_states())

        if len(children) > 1:
            nfa.descr = nfa.descr + ")"
        state = NFA.State()
        state.set_accepting(accept_action)
        nfa.add_state(state)
        return nfa

    @classmethod
    def star_old(cls, child, accept_action=None):
        child = cls.__from_to_string_to_nfa(child)
        nfa = NFA("star")
        state = NFA.State()
        state.add_transition(
            NFA.InputSet.EPSILON,
            child.get_number_of_states() + 1)
        state.add_transition(NFA.InputSet.EPSILON, 1)
        nfa.add_state(state)
        states = child.get_states()
        sink_states = []
        for org_states in states:
            state = org_states.clone(1)
            state.reset_accepting()
            nfa.add_state(state)
            if not state.get_inputs():
                sink_states.append(state)

        nnn = nfa.get_number_of_states()
        for state in sink_states:
            state.add_transition(NFA.InputSet.EPSILON, nnn)
            state.add_transition(NFA.InputSet.EPSILON, 1)

        state = NFA.State()
        state.set_accepting(accept_action)
        nfa.add_state(state)
        return nfa

    @classmethod
    def star(cls, child, accept_action=None):
        child = cls.__from_to_string_to_nfa(child)
        nfa = NFA("star")
        states = child.get_states()
        sink_states = []
        state_indices = []
        for org_states in states:
            state = org_states.clone(0)
            state_idx = nfa.add_state(state)
            if state.is_accepting:
                state.set_accepting(accept_action)
                sink_states.append(state)
                state_indices.append(state_idx)

        for state in sink_states:
            state.add_transition(NFA.InputSet.EPSILON, 0)

        for idx in state_indices:
            nfa.states[0].add_transition(NFA.InputSet.EPSILON, idx)

        nfa.descr = "(%s)*" % child

        return nfa

    @classmethod
    def clone(cls, src, accept_action=None):
        src = cls.__from_to_string_to_nfa(src)
        nfa = NFA("same")
        states = src.get_states()
        for ostate in states:
            state = ostate.clone(0)
            if state.is_accepting:
                state.set_accepting(accept_action)
            nfa.add_state(state)
        return nfa

    @classmethod
    def plus(cls, child, accept_action=None):
        child = cls.__from_to_string_to_nfa(child)
        nfa = NFA("plus")
        states = child.get_states()
        sink_states = []
        nfa.descr = "+(%s)" % child
        for org_states in states:
            state = org_states.clone(0)
            nfa.add_state(state)
            if state.is_accepting:
                state.set_accepting(accept_action)
                sink_states.append(state)

        for state in sink_states:
            state.add_transition(NFA.InputSet.EPSILON, 0)

        return nfa

    @classmethod
    def optional(cls, child, accept_action=None):
        child = cls.__from_to_string_to_nfa(child)
        nfa = NFA("optional")

        state = NFA.State()
        state.add_transition(NFA.InputSet.EPSILON, 1)
        state.add_transition(
            NFA.InputSet.EPSILON,
            child.get_number_of_states())
        nfa.add_state(state)
        states = child.get_states()
        for org_states in states:
            state = org_states.clone(1)
            nfa.add_state(state)
            if state.is_accepting:
                state.set_accepting(accept_action)

        return nfa

    @classmethod
    def alternative(cls, list_of_choices, accept_action=None):
        nfa = NFA("alternative")
        state_0 = NFA.State()
        nfa.add_state(state_0)
        if len(list_of_choices) == 1:
            nfa.descr = ""
        else:
            nfa.descr = "("
        sink_states = []
        first = True
        for child_nfa in list_of_choices:
            child_nfa = cls.__from_to_string_to_nfa(child_nfa)
            if first:
                first = False
                nfa.descr = nfa.descr + "%s" % child_nfa
            else:
                nfa.descr = nfa.descr + "|%s" % child_nfa
            states = child_nfa.get_states()
            base_idx = nfa.get_number_of_states()
            state_0.add_transition(NFA.InputSet.EPSILON, base_idx)
            for state in states:
                new_state = state.clone(base_idx)
                nfa.add_state(new_state)
                if new_state.is_accepting and accept_action is not None:
                    new_state.set_accepting(accept_action)
                if not new_state.get_inputs():
                    sink_states.append(new_state)
        if len(list_of_choices) > 1:
            nfa.descr = nfa.descr + ")"
        return nfa


def __test_single_input__():
    nfa = NFA.single_input("a")
    visitor = DescribingVisitor()
    nfa.visit(visitor)


def __test_string__():
    nfa = NFA.string("abcdef")
    visitor = DescribingVisitor()
    nfa.visit(visitor)


def __test_sequence__():
    nfa = NFA.sequence([NFA.string("ab"), NFA.single_input("c")])
    visitor = DescribingVisitor()
    nfa.visit(visitor)
    visitor = GraphVizVisitor("graph.dot")
    nfa.visit(visitor)


def __test_star__():
    nfa = NFA.star(NFA.string("ab"))
    visitor = DescribingVisitor()
    nfa.visit(visitor)
    visitor = GraphVizVisitor("graph.dot")
    nfa.visit(visitor)


def __test_optional__():
    nfa = NFA.optional(NFA.string("ab"))
    visitor = DescribingVisitor()
    nfa.visit(visitor)
    visitor = GraphVizVisitor("graph.dot")
    nfa.visit(visitor)


def __test_alternative__():
    nfa = NFA.alternative([NFA.string("ab"), NFA.string("cd")])
    visitor = DescribingVisitor()
    nfa.visit(visitor)
    visitor = GraphVizVisitor("graph.dot")
    nfa.visit(visitor)


def __test_alternative_and_star__():
    alt = NFA.alternative([NFA.string("ab"), NFA.string("cd")])
    nfa = NFA.star(alt)
    visitor = DescribingVisitor()
    nfa.visit(visitor)
    visitor = GraphVizVisitor("graph.dot")
    nfa.visit(visitor)


def __test_alternative_and_sequence__():
    alt = NFA.alternative([NFA.string("ab"), NFA.string("cd")])
    nfa = NFA.sequence([alt, NFA.string("ef")])
    visitor = DescribingVisitor()
    nfa.visit(visitor)
    visitor = GraphVizVisitor("graph.dot")
    nfa.visit(visitor)
