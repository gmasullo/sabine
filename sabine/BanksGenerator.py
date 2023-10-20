# TODO:
#      -  add a check that every token is defined somewhere
#      - tokens "implicetily" defined in the grammar as string are not working!!!!
# 
# In the documentation should be noted that mid-rule actions behave differently
# from how they behave with bison:
# - in bison, mid-rule actions counts as an element of the rule, effectively
#   adding  an index more at end. 
# - in sabine, mid-rule actions are only executed when the symbol on their
#   left is shifted either reduced, but they do not count as a new rule component
# As an example, consider:
#
#   symb_A : symb_B symb_C %{ /* mid-rule action */ %} symb_D %{ $$ = $3 }%
#
# using bison, in the action to reduce the rule ( "$$ = $3") the $3 refers
# the value returned by mid-rule  "/* mid-rule action */".
# using sabine, instead, the $3 refer to symb_D


import argparse,os,sys,traceback
from copy import deepcopy,copy
import operator

from sabine import GabrielLoader 
from sabine.Grammar import Grammar,PDA
from sabine.nfa import NFA
from sabine.dfa import DFA
from sabine.Ignore import Ignore
from sabine.Ignore import MoreInput
from sabine.Ignore import ContextDepToken
from sabine import BanksBackends
from sabine import __version__ 

def print_debug_idx(vec):
  print ("[",end='')
  for i in range(len(vec)):
    print ("%5d"%i,end='')
  print ("]")
def print_debug_formatted(vec):
  print ("[",end='')
  for i in vec:
    print ("%5d"%i,end='')
  print ("]")


class TokenData:
  def __init__(self,idx,label,token_type):
    self.idx = idx
    self.label = label
    self.token_type = token_type
      
  def __repr__(self):
    return "<label:'%s',idx=%d>"%(self.label,self.idx)
  def __str__(self):
    return "<label:'%s',idx=%d, token_type=%s>"%(self.label,self.idx,self.token_type)

class BanksGenerator:

  class ParserTables:
    def __init__(self,rules,states,nonterminals_dict,terminals_dict):
      neg_inf = -len(rules)-10
      neg_inf_accept = neg_inf - 1
      self.neg_inf = neg_inf
      self.neg_inf_accept = neg_inf_accept

      self.states = states
      self.rules = rules
      self.def_reduces = []
      self.sab_pact = [ neg_inf ] * len(states)
      self.sab_table = [ ]
      self.sab_check = [ ]

      sta = 0
      for st_i in range(len(states)):
        st = states[st_i]
        assert(st_i == st.idx)

        if st.default == None:
          self.def_reduces.append(neg_inf)
        else:
          self.def_reduces.append(st.default.rule)

        if st.accept != None:
          assert(st.default == None)
          self.def_reduces[-1] = neg_inf_accept

        min_idx, state_couples = self.__create_state_row(st,nonterminals_dict,terminals_dict,neg_inf)

        if len(state_couples) == 0:
          self.sab_pact[st_i] = neg_inf
          continue

        offset = 0
        found = False
        while not found:
          found = True
          idx = offset
          for couple in state_couples:
            if idx >= len(self.sab_table):
              break
            if self.sab_table[idx] != neg_inf or self.sab_check[idx] == couple[2]:
              found = False
              offset = offset + 1
              break
            idx = idx + couple[0]

        idx = offset
        self.sab_pact[st_i] = offset - min_idx
        for couple in state_couples:
          if idx >= len(self.sab_table):
            add = [ neg_inf ] * (idx - len(self.sab_table) + 1)
            self.sab_table.extend(add)
            self.sab_check.extend(add)

          self.sab_table[idx] = couple[1]
          self.sab_check[idx] = st_i

          value = self.sab_check[sta]
          for ii in range(sta,idx):
            if self.sab_table[ii] == neg_inf:
              self.sab_check[ii] = value 
            value = value + 1
          sta = idx
          idx = idx + couple[0]
          
      for i in range(len(self.sab_table)):
        if self.sab_table[i] == neg_inf:
          self.sab_check[i] = neg_inf

    def __update_min_max(self,value,min,max):
      if value < min:
        min = value
      if value > max:
        max = value
      return min,max

    def __create_state_row(self,
        state,
        nonterminals_dict,
        terminals_dict,neg_inf):
        
      total_elements = (len(terminals_dict)+len(nonterminals_dict))

      max_idx = -total_elements
      min_idx = total_elements

      vector = [neg_inf] * total_elements

      for symb in state.actions:
          for act_idx in range(len(state.actions[symb])):
             act = state.actions[symb][act_idx]
             if act.get_action_name() == "shift":
                 assert(symb == act.symb)
                 term_idx = terminals_dict[symb]
                 assert(vector[term_idx] == neg_inf)
                 vector[term_idx] = act.dest
                 min_idx, max_idx = self.__update_min_max(term_idx,min_idx,max_idx)
             elif act.get_action_name() == "goto":
                 assert(symb == act.symb)
                 term_idx = nonterminals_dict[symb]
                 assert(vector[term_idx] == neg_inf)
                 vector[term_idx] = act.dest
                 min_idx, max_idx = self.__update_min_max(term_idx,min_idx,max_idx)
             elif act.get_action_name() == "reduce":
                 assert(symb == act.symb)
                 term_idx = terminals_dict[symb]
                 assert(vector[term_idx] == neg_inf)
                 vector[term_idx] = -act.rule
                 min_idx, max_idx = self.__update_min_max(term_idx,min_idx,max_idx)

      if min_idx > max_idx:
        return 0, []
      vector = vector[min_idx:max_idx+1]
      couples = [[0,vector[0],min_idx]]
      idx = 1

      while idx < len(vector):
        if vector[idx] != neg_inf:
          prev_couple  = couples[-1]
          prev_couple[0] = idx - prev_couple[0]
          couple = [idx, vector[idx], idx + min_idx  ] 
          couples.append(couple)
        idx = idx + 1

      return min_idx,couples

  def __generate_pda_description(self,pda,outputfilename):
    f = open(outputfilename,"w")
    pda. describe(output_stream=f)
    f.close()


  class TokenizerTables:
    IgnoreId = -33
    MoreInputId = -34
    NoTypeId = -35
    def __init__(self,name,_id,pda,terminals_idx,token_actions,used_types):
      inputs_trans = { }
      for i in range(len(pda.states)):
        state = pda.states[i]
        for inp in state.transitions:
          assert(len(state.transitions[inp].keys()) == 1)
          dest_state = list(state.transitions[inp].keys())[0]
          if not inp in inputs_trans:
            idx = len(inputs_trans)
            inputs_trans[inp] = idx

      states = [ ]
      state_data = [ ]
      for i in range(len(pda.states)):
        t_state = pda.states[i]
        state =  [-1] * len(inputs_trans)
        if t_state.is_accepting:
          if t_state.data.token_type == Ignore:
            state.append(self.IgnoreId)
          elif t_state.data.token_type == MoreInput:
            state.append(self.MoreInputId)
          elif isinstance(t_state.data.token_type, ContextDepToken):
            state.append(self.NoTypeId) ### TODO: to be checked
          elif t_state.data.token_type == None:
            state.append(self.NoTypeId)
          else:
            state.append(used_types[t_state.data.token_type])
          assert(t_state.data.label in terminals_idx)
          state.append(terminals_idx[t_state.data.label])
        else:
          state.append(-1)
          state.append(-1)
        number_of_allowed_transictions = 0
        for direct_inp in t_state.transitions:
          dest_state = list(t_state.transitions[direct_inp].keys())[0]
          trans_inp = inputs_trans[direct_inp]
          assert(trans_inp < len(inputs_trans))
          state[trans_inp] = dest_state
          if dest_state != -1:
            number_of_allowed_transictions = number_of_allowed_transictions + 1
        state.append(number_of_allowed_transictions)
        states.append(state)
        if t_state.is_accepting:
          idx = terminals_idx[t_state.data.label]
          state_data.append([t_state.is_accepting,t_state.data])
        else:
          state_data.append(None)

      self.input_trans_table = [-1] * 256

      for i in range(0,256):
        if i in inputs_trans:
          self.input_trans_table[i] = inputs_trans[i]

      self.name = name
      self.id = _id
      self.states = states
      self.state_data = state_data
      self.input_trans = inputs_trans
      self.terminals_idx = terminals_idx
      self.token_actions = token_actions

  def __init__(self,name,
      tokenizers,
      productions,#
      associativity,#
      rule_assoc,#
      type_manager,
      reducer,
      accept_action,
      nonterminal_types,
      precode,
      postcode,
      semcontext,
      symb_descr=None,
      token_actions={},
      types_definition={},
      options=None):
    self.__handle_options(options)
    grammar = Grammar(name,productions,associativity,rule_assoc,symb_descr=symb_descr)
    pda = PDA(grammar,trace_creation=False)
    self.num_of_conflicts = len(pda.conflicts)

    if self.output_descr !=  None:
      self.generate_pda_descr(pda,self.output_descr)

    self.backend = None
    if "backend" in options:
      self.backend = options["backend"]
    self.__create_tokenizers(pda.terminals,tokenizers,token_actions)
    self.terminals_idx["$end"] = len(self.terminals_idx)
    self.terminals_idx["$invalid_char"] = len(self.terminals_idx)
    self.terminals_idx["$error"] = len(self.terminals_idx)
    self.__prepare_path()
    self.precode = precode
    self.postcode = postcode
    self.semcontext = semcontext
    self.symb_descr = symb_descr
    self.types_definition = types_definition

    self.symbols_types.update(nonterminal_types)

    for s in grammar.terminals:
      if s not in self.terminals_idx and s != "$error":
        raise ValueError("Symbol '%s' is used in the productions, but not defined as terminal neither as nonterminal"%(s))

    base = len(self.terminals_idx)
    self.nonterminals_idx = { }

    for nonterm in pda.nonterminals:
      if nonterm not in self.nonterminals_idx:
        _id = len(self.nonterminals_idx) + base
        self.nonterminals_idx[nonterm] = _id

    self.parser = self.ParserTables(grammar.productions,pda.states,self.nonterminals_idx,self.terminals_idx)


  def __create_tokenizers(self,grammar_terminals,tokenizers,token_actions):
    self.tokenizers = [ ]
    self.terminals_idx = {}
    self.used_types = {}
    self.tokenizers_not_used_symbols = []
    self.tknzr_idx = {}
    self.symbols_types = {}

    dfas = {}

    for tok_name in tokenizers:
      dfas[tok_name] = self.__tokenizer(tok_name,tokenizers[tok_name],grammar_terminals)

    dfa = dfas["$default"]
    self.tknzr_idx = { "$default": 0 }
    if "$default" in token_actions:
      acts = token_actions["$default"]
    else:
      acts = {}
    self.tokenizers = [
      self.TokenizerTables("$default",0,dfa,self.terminals_idx,acts,self.used_types)
    ]
    for dfa_name in dfas:
      if dfa_name != "$default":
        _id = len(self.tokenizers)
        self.tknzr_idx[dfa_name] = _id 
        dfa = dfas[dfa_name]
        if token_actions.has_key(dfa_name):
          acts = token_actions[dfa_name]
        else:
          acts = {}
        self.tokenizers.append(self.TokenizerTables(dfa_name,_id,dfa,self.terminals_idx,acts,self.used_types))

  def __prepare_path(self):
    self.own_path = os.path.dirname(os.path.realpath(__file__)) 
    self.runtime_path = os.path.join(self.own_path,"BanksRunTime")
    print ("    - using runtime in '%s'"%(self.runtime_path))

  def generate_pda_descr(self,pda,filename):
    f = open(filename,"w")
    pda.describe(f)
    f.close()

  class OutputFile:
    """
      This is a wrapper around a file open in "write" mode, intended to be used
      when the generator is generating output files.
      It is implementing:
        - write function (with same interface as original file write)
        - insert_file function (insert the content of a given text file into itself)

      Internally the class is counting the number of inserted lines, so that
      when the generator is inserting files it can add preprocessor directive
      to correctly mark the file and line numbers for the compiler.

      NOTE: This class is not enough smartly implemented, but so far it is working 
            (Expecially on counting the lines)

      NOTE: This is class is outputing the "# <file> <line>" directives as
            understood by GNU C compiler: something must be put in place
            to support different languages
    """
    def __init__(self,name):
      self.name = name
      self.f = None 
      self.line_count = 0

    def write(self,string):
      self.f.write(string)
      self.line_count = self.line_count + string.count("\n")

    def insert_file(self,file_name):
      self.f.write("\n#line 1 \"%s\"\n"%file_name)
      self.line_count = self.line_count + 2
      for line in open(file_name):
        self.f.write(line) 
        self.line_count = self.line_count + 1
      self.line_count = self.line_count + 2
      self.f.write("\n#line %d \"%s\"\n"%(self.line_count,self.name))

    def __exit__(self,type,value,traceback):
      print ("    - closing file '%s'"%self.name)
      self.f.close()
      self.f = None

    def __enter__(self):
      print ("    - opening file '%s'"%self.name)
      self.f = open(self.name,"w")
      return self

    def close(self):
      if self.f != None:
        self.f.close()

  def __sanity_check(self):
    if self.output_file_name == None and self.skeleton == None:
      raise ValueError("No output file name defined")

    if self.backend_class == None:
      raise ValueError("No backend speficied")

  def __get_options(self,name,options,def_value):
    if options != None and name in options:
      return  options[name]
    else:
      return def_value

  def __handle_options(self,options):
    self.verbose = self.__get_options("verbose",options,False)
    self.output_file_name = self.__get_options("output_file",options,None)
    self.backend_class = self.__get_options("backend",options,None)
    self.output_descr = self.__get_options("output-descr",options,None)
    self.skeleton = self.__get_options("generate-skeleton",options,None)


  def __tokenizer(self,name,tokens,grammar_terminals):
    if type(tokens) != type([]):
      raise TypeError("Tokens must be a list")
    lst = [ ]
    if len(tokens) == 0:
      raise ValueError("No token defined")
    for token in tokens:
      if type(token) != type([]):
        raise TypeError("Each single Token must be a list")
      if len(token) != 3:
        raise ValueError("Each token must be formed as [<TOKEN_LABEL>, <TOKEN_NFA>, <TOKEN_TYPE>] instead is '%s'"%(token))

      label = token[0]
      nfa = token[1]
      ttype = token[2]

      if label not in grammar_terminals and ttype != Ignore and ttype != MoreInput and not isinstance(ttype,ContextDepToken):
        self.tokenizers_not_used_symbols.append(label)
        continue

      if ttype not in self.used_types:
        _id = len(self.used_types)
        self.used_types[ttype] = _id

      if label not in self.terminals_idx:
        _id =  len(self.terminals_idx)
        self.terminals_idx[label] = _id

      if label not in  self.symbols_types:
        self.symbols_types[label] = ttype


      if type(label) != type(""):
        raise ValueError("Token label must be a string")

      # in case of token having a "None" as nfa
      # we need to add it to the list of possible
      # tokens but not on the list of tokens
      # for the token recognizer
      if nfa is None:
        continue

      if not isinstance(nfa,NFA):
        raise ValueError("Token nfa must be an NFA (is a '%s')"%nfa)

      if label[0] == "$":
        raise ValueError("Token '%s' is starting with '$', this is not allowed")

      token_data = TokenData(idx = _id, label = label, token_type = ttype)
      lst.append(NFA.clone(nfa,token_data))
    nfa = NFA.alternative(lst)
    dfa = DFA(nfa)
    return dfa

  def __pda(self,name,productions,associativity,rule_assoc,symb_descr,describe=False):
    assert(False)
    grammar = Grammar(name,productions,associativity,rule_assoc,symb_descr=symb_descr)
    pda = PDA(grammar,trace_creation=describe)

    if len(pda.conflicts) > 0:
      print ("Grammar has %d conflicts:"%len(pda.conflicts))
      for confl in pda.conflicts:
        print (" - %s"%confl)
        confl.state.describe(True)
        print ("\n\n")

    if describe:
      grammar.describe()
      pda.describe()
    return pda

  def generate(self):
    if self.backend is None:
      backend_class = BanksBackends.get_default()
    else:
      print ("------>",self.backend,"<-----")
      backend_class = BanksBackends.get_backend(self.backend)
    backend = backend_class()
    backend.generate(self)

  @classmethod
  def fromDict(cls,dict_data,reducer,type_manager,options=None):
    if "tokenizers" in dict_data:
      tokenizers = dict_data["tokenizers"]
    else:
      tokenizers = {}
    tokenizers["$default"] = dict_data["tokens"]

#if dict_data.has_key("types"):
    if "nonterminal_types" in dict_data:
      nonterminal_types = dict_data["nonterminal_types"]
    else:
      nonterminal_types = { }

    return cls(
        dict_data["name"],
        tokenizers,
        dict_data["grammar"],
        dict_data["symb_precedence"],
        dict_data["rule_precedence"],
        type_manager,
        reducer,
        accept_action = dict_data["accept_action"],
        symb_descr = dict_data["symb_descr"],
        nonterminal_types = nonterminal_types,
        precode = dict_data["precode"],
        postcode = dict_data["postcode"],
        semcontext = dict_data["semanthic_context"],
        token_actions = dict_data["token_actions"],
        types_definition = dict_data["types"],
        options = options)

def do_work():
  print(f"This is sabine {__version__}")
  args = parse_cmd_line()
  if args.print_backends:
      BanksBackends.print_backends()
      sys.exit(0)

  get_current_working_directory()
  try:
    reducer = None
    print ("    - loading grammar '%s'..."%args.grammar_file,end='')
    try:
        grammar_data = GabrielLoader.get_parser_data(args.grammar_file,opt_trace=False)
    except FileNotFoundError:
        print ("error: not able to read '%s'"%(args.grammar_file))
        sys.exit(1)
    print ("ok")

    if args.output == None:
        args.output = "sabine-parser"

    options = {
      "output_file": args.output,
      "output-descr": args.pda_descr,
      "backend": args.backend
    }

#banks = BanksGenerator.fromDict(grammar_data,reducer,sem_convert(),options)
    banks = BanksGenerator.fromDict(grammar_data,reducer,None,options)
    banks.generate()


    if banks.num_of_conflicts > 0:
      print ("WARNING: grammar has %d conflicts"%banks.num_of_conflicts)
  except ValueError as e:
    if args.dump_stack:
       print ('-'*60)
       traceback.print_exc(file=sys.stdout)
       print ('-'*60)
    print ("\nError:",e)
    sys.exit(1)

def load_module(reducer_name):
  parts = reducer_name.split(".")
  mod_name = parts[0]
  cls_name = parts[1]

  try:
    reducer_module = __import__(mod_name)
  except ImportError as e:
    print ("FATAL: cannot import '%s'"%mod_name)
    sys.exit(1)

  if not cls_name in reducer_module:
    print ("FATAL: cannot find class '%s' on module '%s'"%(cls_name,mod_name))
    sys.exit(1)

  return reducer_module.__dict__[cls_name]

def generate_output_filename(self,infile,ext=".py"):
  parts = os.path.splitext(infile)
  return parts[0] + ext

def get_current_working_directory():
  cwd = os.getcwd()
  sys.path.append(cwd)


def parse_cmd_line():
  parser = argparse.ArgumentParser(description='BanksGenerator. A parser generator.')
  parser.add_argument('grammar_file', help='grammar source file name')
  parser.add_argument('-o', '--output',help='output file name')
  parser.add_argument('-x', '--stack-on_exc',
      action="store_true", dest="dump_stack", default=False,
      help="""When a exception is thrown for a error into the grammar, dump the back trace (useful for sabine developer) """)
  parser.add_argument('-s', '--print-backends',
      action="store_true", dest="print_backends", default=False,
      help="""Print available backends""")
  parser.add_argument('-b', '--backend', 
      help="""specify backend""")
  parser.add_argument('-d', '--pda-descr',help="""generate description of pda""")

  args = parser.parse_args()

  if args.grammar_file == None:
    print ("FATAL: no source grammar")
    sys.exit(1)

#if args.output == None:
##    args.output = self.__generate_output_filename(args.grammar_file)

#  if args.reducer == None:
#    print "FATAL: please provide a reducer class (try '-h' for help)"
#    sys.exit(1)

#  if args.sem_convert == None:
#    args.sem_convert = "SemanticValuesManager.SemanticValuesManager"

  return args


if __name__ == "__main__":
  do_work()

