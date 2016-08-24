from copy import deepcopy
from nfa import NFA
from nfa import DescribingVisitor

def __create_string_from_states__(list_of_states):
   sorted_list = sorted(list_of_states)
   string = ""
   for s in sorted_list:
     assert(type(s) == type(1))
     string = string + "%d_"%s
   return string

class DFA(NFA):
  def __init__(self,nfa):
    NFA.__init__(self,"dfa")


    state = DFA.State()
    self.add_state(state)
    state_indices = nfa.get_epsilon_closure(0)
    descr_string = __create_string_from_states__(state_indices)


    visited_states = { descr_string: 0 }
    states_to_visit = [ [ state, state_indices ] ]

#accepted_states = { }

    while states_to_visit:
      
      el = states_to_visit.pop()
      current_state = el[0]
      current_state_indices = el[1]
      inputs = nfa.get_all_inputs(current_state_indices)


      accpt = nfa.are_accepting(current_state_indices)
      assert(type(accpt) == type([]) and len(accpt) == 3 and type(accpt[0]) == type(True))
      if accpt[0]:
        data = accpt[1]
#accepted_states[accpt[2][0]] = "YES"
#if len(data) > 1:
#print "Warning: more than one accepting data on set state: ",current_state_indices
#for d in data:
#            print "  - '%s'"%d
        current_state.set_accepting(data[0])

      for inp in inputs:
        if inp == DFA.InputSet.EPSILON:
          continue

        destinations = nfa.get_epsilon_closure(nfa.get_destinations(current_state_indices,inp))
        descr_string = __create_string_from_states__(destinations)

        if descr_string not in visited_states:
           new_state = DFA.State()
           idx  = self.add_state(new_state)
           visited_states[descr_string] = idx
           states_to_visit.append([ new_state, destinations])
           current_state.add_transition(inp,idx)
        else:
           idx = visited_states[descr_string]
           current_state.add_transition(inp,idx)


if __name__ == "__main__":
  visitor = DescribingVisitor()
  nfa = NFA.alternative([NFA.string("ab_1","FIRST",),NFA.string("ab_2","SECOND")])
  nfa.visit(visitor)
  print "--------------"
  dfa = DFA(nfa)
  dfa.visit(visitor)

  oo = dfa.run("ab_3")
  print oo

