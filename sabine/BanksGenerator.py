# TODO:
#       add a check that every token is defined somewhere
import argparse,os,sys,imp
from copy import deepcopy,copy
import GabrielLoader 
import operator
from Grammar import Grammar,PDA
from nfa import NFA
from dfa import DFA
from Ignore import Ignore
from Ignore import MoreInput

from BanksBackends.CBackend import CBackend



   
    




def print_debug_idx(vec):
  print "[",
  for i in range(len(vec)):
    print "%5d"%i,
  print "]"
def print_debug_formatted(vec):
  print "[",
  for i in vec:
    print "%5d"%i,
  print "]"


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
          dest_state = state.transitions[inp].keys()[0]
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
          elif t_state.data.token_type == None:
            state.append(self.NoTypeId)
          else:
            state.append(used_types[t_state.data.token_type])
          state.append(t_state.data.idx)
        else:
          state.append(-1)
          state.append(-1)
        for direct_inp in t_state.transitions:
          dest_state = t_state.transitions[direct_inp].keys()[0]
          trans_inp = inputs_trans[direct_inp]
          assert(trans_inp < len(inputs_trans))
          state[trans_inp] = dest_state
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
      other_types,
      symb_descr=None,
      token_actions={},
      options=None):
    self.__handle_options(options)
    grammar = Grammar(name,productions,associativity,rule_assoc,symb_descr=symb_descr)
    pda = PDA(grammar,trace_creation=False)

    self.__create_tokenizers(pda.terminals,tokenizers,token_actions)
    self.terminals_idx["$end"] = len(self.terminals_idx)
    self.__prepare_path()


  def __create_tokenizers(self,grammar_terminals,tokenizers,token_actions):
    self.tokenizers = [ ]
    self.terminals_idx = {}
    self.used_types = {}
    self.tokenizers_not_used_symbols = []
    self.tknzr_idx = {}

    dfas = {}

    print "Tokenizers:"
    for tok_name in tokenizers:
      dfas[tok_name] = self.__tokenizer(tok_name,tokenizers[tok_name],grammar_terminals)

    dfa = dfas["$default"]
    self.tknzr_idx = { "$default": 0 }
    if token_actions.has_key("$default"):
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
    print "Runtime living in '%s'"%(self.runtime_path)

  def generate_pda_descr(self,filename):
    f = open(filename,"w")
    self.pda.describe(f)
    f.close()


#  def __generate_symbols_tables(self,output_stream):
#    # terminals
#    self.backend_class.generate_symbol_table(output_stream,
#        self.terminals,
#        self.used_types,
#        self.nonterminals,
#        self.nonterminals_descr,
#        self.other_types)

#  def __generate_parser_tables(self,output_stream):
#    self.backend_class.generate_parser_tables(
#        self.nonterminals, self.nonterminals_dict,
#        self.terminals,self.terminals_dict,
#        self.parser_rules,
#        self.parser_states,output_stream)

#  def __generate_reduce_function_list(self,states,rules):
#    functions = { }
#
#    for state in states:
#      if state.default != None and state.default.rule_data != None:
#        func = state.default.rule_data
#        rule_id = state.default.rule
#        rule = rules[rule_id]
#        if func is not None: 
#          if func not in functions:
#            functions[func] = { rule_id: rule }
#          else:
#            if rule_id not in functions[func]:
#              functions[func][rule_id] = rule
#
#      for reduce in state.reduces:
#        if reduce.rule_data == None:
#          continue
#        func = reduce.rule_data
#        rule_id = reduce.rule
#        rule = rules[rule_id]
#        if func not in functions:
#          functions[func] = { rule_id: rule }
#        else:
#          if rule_id not in functions[func]:
#            functions[func][rule_id] = rule
#
#    self.reduce_functions = functions

#  def __generate_tokenizer_tables(self,tokenizer,output_stream): # delete me!!!
#    inputs_trans = { }
#    for i in range(len(tokenizer.states)):
#      state = tokenizer.states[i]
#      for inp in state.transitions:
#        assert(len(state.transitions[inp].keys()) == 1)
#        dest_state = state.transitions[inp].keys()[0]
#        if not inp in inputs_trans:
#          idx = len(inputs_trans)
#          inputs_trans[inp] = len(inputs_trans)
#
#    states = [ ]
#    state_data = [ ]
#    for i in range(len(tokenizer.states)):
#      t_state = tokenizer.states[i]
#      state =  [-1] * len(inputs_trans)
#      if t_state.is_accepting:
#        state.append(t_state.data.idx)
#      else:
#        state.append(-1)
#      for direct_inp in t_state.transitions:
#        dest_state = t_state.transitions[direct_inp].keys()[0]
#        trans_inp = inputs_trans[direct_inp]
#        assert(trans_inp < len(inputs_trans))
#        state[trans_inp] = dest_state
#      states.append(state)
#      state_data.append([t_state.is_accepting,t_state.data])
#    return states, state_data, inputs_trans 
###########################################################

  class OutputFile:
    """
      This is a wrapper aroud a file open in "write" mode, intended to be used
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
      self.f.close()
      self.f = None

    def __enter__(self):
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

      if label not in grammar_terminals and ttype != Ignore and ttype != MoreInput:
        self.tokenizers_not_used_symbols.append(label)
        continue

      if ttype not in self.used_types:
        _id = len(self.used_types)
        self.used_types[ttype] = _id

      if not label in self.terminals_idx:
        _id =  len(self.terminals_idx)
        self.terminals_idx[label] = _id


      if type(label) != type(""):
        raise ValueError("Token label must be a string")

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
    grammar = Grammar(name,productions,associativity,rule_assoc,symb_descr=symb_descr)
    pda = PDA(grammar,trace_creation=describe)

    if len(pda.conflicts) > 0:
      print "Grammar has %d conflicts:"%len(pda.conflicts)
      for confl in pda.conflicts:
        print " - %s"%confl
        confl.state.describe(True)
        print "\n\n"

    if describe:
      grammar.describe()
      pda.describe()
    return pda

  def generate(self):
    backend = CBackend()
    backend.generate(self)

  @classmethod
  def fromDict(cls,dict_data,reducer,type_manager,options=None):

    if "tokenizers" in dict_data:
      tokenizers = dict_data["tokenizers"]
    else:
      tokenizers = {}

    tokenizers["$default"] = dict_data["tokens"]

    if dict_data.has_key("types"):
      other_types = dict_data["types"]
    else:
      other_types = []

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
        other_types = other_types,
        token_actions = dict_data["token_actions"],
        options = options)

def do_work():
  args = parse_cmd_line()
  get_current_working_directory()
#  print "Checking if reducer exists (%s)..."%args.reducer,
#  reducer = load_module(args.reducer)
#  print "ok"
  reducer = None
  print "Checking if semantic converter exists (%s)..."%args.sem_convert
  sem_convert = load_module(args.sem_convert)
  print "ok"
  print "Loading grammar '%s'..."%args.grammar_file,
  grammar_data = GabrielLoader.get_parser_data(args.grammar_file,opt_trace=False)
  print "ok"

  options = {
    "output_file": args.output,
    "backend": CBackend(),
    "output-descr": args.pda_descr,
    "generate-skeleton": args.reducer_skeleton
  }

  banks = BanksGenerator.fromDict(grammar_data,reducer,sem_convert(),options)
  banks.generate()

def load_module(reducer_name):
  parts = reducer_name.split(".")
  mod_name = parts[0]
  cls_name = parts[1]

  try:
    reducer_module = __import__(mod_name)
  except ImportError as e:
    print "FATAL: cannot import '%s'"%mod_name
    sys.exit(1)

  if not reducer_module.__dict__.has_key(cls_name):
    print "FATAL: cannot find class '%s' on module '%s'"%(cls_name,mod_name)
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
  parser.add_argument('-r', '--reducer',help="""class to be used as reducer. must be in the form 'module.class' and module must be reachable from PYTHON_PATH either in current directory""")
  parser.add_argument('-s', '--sem-convert',help="""class to be used as semanthic values convert (for terminal symbols). must be in the form 'module.class' and module must be reachable from PYTHON_PATH either in current directory""")
  parser.add_argument('-d', '--pda-descr',help="""generate description of pda""")
  parser.add_argument('-k', '--reducer-skeleton',help="""generate reducer skeleton from reducing functions""")

  args = parser.parse_args()

  if args.grammar_file == None:
    print "FATAL: no source grammar"
    sys.exit(1)

#if args.output == None:
##    args.output = self.__generate_output_filename(args.grammar_file)

  if args.reducer == None:
    print "FATAL: please provide a reducer class (try '-h' for help)"
    sys.exit(1)

  if args.sem_convert == None:
    args.sem_convert = "SemanticValuesManager.SemanticValuesManager"

  return args


if __name__ == "__main__":
  do_work()

