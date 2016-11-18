import argparse,os,sys,imp
from copy import deepcopy,copy
import GabrielLoader 
from Grammar import Grammar,PDA
from nfa import NFA
from dfa import DFA
from Ignore import Ignore


class TokenData:
  def __init__(self,label,token_type,conversion_func):
    pass


class BanksGenerator:
  def __init__(self,name,tokens,grammar,associativity,rule_assoc,type_manager,reducer,accept_action,symb_descr=None,options=None):
    self.__handle_options(options)
    print "Creating banks"
    tokenizer, terminals_idx = self.__tokenizer(tokens,type_manager)
    pda = self.__pda(name,grammar,associativity,rule_assoc,symb_descr,self.verbose)

    self.tokenizer = tokenizer
    self.terminals_idx = terminals_idx
    self.pda = pda

    self.__sanity_check()

  def __generate_tokenizer_tables(self):
    inputs_trans = { }
    for i in range(len(self.tokenizer.states)):
      state = self.tokenizer.states[i]
      for inp in state.transitions:
        assert(len(state.transitions[inp].keys()) == 1)
        dest_state = state.transitions[inp].keys()[0]
        if not inp in inputs_trans:
          idx = len(inputs_trans)
          inputs_trans[inp] = len(inputs_trans)

    states = [ ]
    for i in range(len(self.tokenizer.states)):
      t_state = self.tokenizer.states[i]
      state = [255] * len(inputs_trans)
      for direct_inp in t_state.transitions:
        dest_state = t_state.transitions[direct_inp].keys()[0]
        trans_inp = inputs_trans[direct_inp]
        assert(trans_inp < len(inputs_trans))
        state[trans_inp] = dest_state
        states.append(state)

    



    
    input_trans_table = "input_tr = [\n   "
    for i in range(0,256):
      if i in inputs_trans:
        bit = "%3d,"%inputs_trans[i]
      else:
        bit = "255,"
      if i % 16 == 15:
        bit = bit + "\n   "
      input_trans_table = input_trans_table + bit
    input_trans_table = input_trans_table + "]\n"
    print input_trans_table

        
  def generate(self):
    self.__sanity_check()
    print "Generating '%s'"%self.output_file_name
    self.__generate_tokenizer_tables()

  def __sanity_check(self):
    if self.output_file_name == None:
      raise ValuError("No output file name defined")

  def __get_options(self,name,options,def_value):
    if options != None and name in options:
      return  options[name]
    else:
      return def_value

  def __handle_options(self,options):
    self.verbose = self.__get_options("verbose",options,False)
    self.output_file_name = self.__get_options("output_file",options,None)

  def __tokenizer(self,tokens,type_manager):
    if type(tokens) != type([]):
      raise TypeError("Tokens must be a list")
    lst = [ ]
    terminal_idx = {}
    for token in tokens:
      if type(token) != type([]):
        raise TypeError("Each single Token must be a list")
      if len(token) != 3:
        raise ValueError("Each token must be formed as [<TOKEN_LABEL>, <TOKEN_NFA>, <TOKEN_TYPE>] instead is '%s'"%(token))
      label = token[0]
      nfa = token[1]
      ttype = token[2]
      conv_fun = type_manager.get_converter_function(ttype)

      if type(label) != type(""):
        raise ValueError("Token label must be a string")

      if not isinstance(nfa,NFA):
        raise ValueError("Token nfa must be an NFA (is a '%s')"%nfa)

#if not self.__check_valid_token_type__(ttype):
#        raise ValueError("Token type '%s' is not known"%ttype)

      if conv_fun == None and ttype != None and ttype != Ignore:
        raise ValueError("Token '%s' has unknown type '%s'"%(label,ttype))

      if label[0] == "$":
        raise ValueError("Token '%s' is starting with '$', this is not allowed")

      terminal_idx[label] = "YES"

      token_data = TokenData(label = label, token_type = ttype, conversion_func = conv_fun)
      lst.append(NFA.clone(nfa,token_data))
    nfa = NFA.alternative(lst)
    dfa = DFA(nfa)
    return dfa, terminal_idx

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

  @classmethod
  def fromDict(cls,dict_data,reducer,type_manager,options=None):
    return cls(
        dict_data["name"],
        dict_data["tokens"],
        dict_data["grammar"],
        dict_data["symb_precedence"],
        dict_data["rule_precedence"],
        type_manager,
        reducer,
        accept_action = dict_data["accept_action"],
        symb_descr = dict_data["symb_descr"],
        options = options)

def do_work():
  args = parse_cmd_line()
  get_current_working_directory()
  print "Checking if reducer exists (%s)..."%args.reducer,
  reducer = load_module(args.reducer)
  print "ok"
  print "Checking if semantic converter exists (%s)..."%args.sem_convert
  sem_convert = load_module(args.sem_convert)
  print "ok"
  print "Loading grammar '%s'..."%args.grammar_file,
  grammar_data = GabrielLoader.get_parser_data(args.grammar_file,opt_trace=False)
  print "ok"

  options = {
    "output_file": args.output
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

  args = parser.parse_args()

  if args.grammar_file == None:
    print "FATAL: no source grammar"
    sys.exit(1)

  if args.output == None:
    args.output = self.__generate_output_filename(args.grammar_file)

  if args.reducer == None:
    print "FATAL: please provide a reducer class (try '-h' for help)"
    sys.exit(1)

  if args.sem_convert == None:
    args.sem_convert = "SemanticValuesManager.SemanticValuesManager"

  return args


if __name__ == "__main__":
  do_work()

