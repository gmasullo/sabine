import argparse,os,sys,imp
from copy import deepcopy,copy
import GabrielLoader 
from Grammar import Grammar,PDA
from nfa import NFA
from dfa import DFA
from Ignore import Ignore

class CBackend:
  descr = """ 
        This is a backend for BanksGenerator. It generate a C parser.
    """
  output_ext = ".c",
  streams = "stream.c"
  tokenizer = "tokenizer.c"
  trailing_code = "trailing.c"
  leading_code = "leading.c"


  @classmethod
  def generate_terminal_table(cls,stream,terminals,used_terminal_types,other_types):
    stream.write("struct sab_sem_value {\n")
    stream.write("   unsigned char kind;\n")
    stream.write("   union {\n")
    # semantic values
    for s in used_terminal_types:
      if s == Ignore or s == None:
        continue
      elif s == "string":
        stream.write("    const char * v_string;\n");
      elif s == "string_literal":
        stream.write("    const char * v_string_literal;\n");
      else:
        raise ValueError("Unhandled semanthic type: '%s'"%s)

    for s in other_types:
        stream.write("    %s  v_%s;\n"%(s[1],s[0]))

    stream.write("  } value;\n")
    stream.write("};\n")
    ###############################

    # terminal symbols
    stream.write("""static struct {
      const char * label;
    } sab_terminals[] = {
  """)

    max_len = 0
    for term in terminals:
      if len(term.label) > max_len:
        max_len = len(term.label)
    
    tot_len = max_len + 24
    for i in range(len(terminals)):
      term = terminals[i]
      str = "{ /* %4d */.label = \"%s\" }, "%(i,term.label)
      w = stream.write(str)
      stream.write(" " * (tot_len - len(str)))
      if i % 4 == 3:
        stream.write("\n  ")
          
    stream.write("\n};\n")
    stream.write("enum { sab_eof = %s };\n"%(len(terminals)))

  @classmethod
  def generate_tokenizer_tables(cls,input_trans,states,states_data,output_file):
    output_file.write("enum { sab_n_inputs = %s };\n"%(len(input_trans)))
    input_trans_table = "static unsigned char sab_input_tr[] = {\n   "
    for i in range(0,256):
      if i in input_trans:
        bit = "%3d,"%input_trans[i]
      else:
        bit = "-1,"
      if i % 16 == 15:
        bit = bit + "\n   "
      input_trans_table = input_trans_table + bit
    input_trans_table = input_trans_table + "};\n"
    output_file.write(input_trans_table)

    for idx in range(len(states)):
      state = states[idx]
      str = "static int s_%d[] = {\n  "%idx
      ln = len(state)
      for tr_i in range(ln):
        dst = state[tr_i]
        str = str + "%3d,"%dst
        if tr_i % 32 == 31 and tr_i < ln-1:
          str = str + "\n  "
      str = str + "\n};\n"
      output_file.write(str)

    output_file.write("static int * sab_state_vector[] = {\n")
    for idx in range(len(states)):
      output_file.write("s_%d,"%idx)
      if idx % 32 == 31:
        output_file.write("\n")
    output_file.write("};\n")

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
  def __init__(self,name,tokens,productions,associativity,rule_assoc,type_manager,reducer,accept_action,other_types,symb_descr=None,options=None):
    self.__handle_options(options)
    print "Creating banks"
    grammar = Grammar(name,productions,associativity,rule_assoc,symb_descr=symb_descr)
    tokenizer, used_terminals, used_types = self.__tokenizer(tokens,grammar)
    self.tokenizer = tokenizer
    self.used_terminals = used_terminals
    self.used_types = used_types
    self.other_types = other_types

    self.__sanity_check()
    self.__prepare_path()

  def __prepare_path(self):
    self.own_path = os.path.dirname(os.path.realpath(__file__)) 
    self.runtime_path = os.path.join(self.own_path,"BanksRunTime")
    print "Banks leaving in '%s'"%(self.own_path)
    print "Banks runtime leaving in '%s'"%(self.runtime_path)

  def __generate_symbols_tables(self,output_stream):
    # terminals
    self.backend_class.generate_terminal_table(output_stream,self.used_terminals,self.used_types,self.other_types)

  def __generate_tokenizer_tables(self,output_stream):
    inputs_trans = { }
    for i in range(len(self.tokenizer.states)):
      state = self.tokenizer.states[i]
      for inp in state.transitions:
        assert(len(state.transitions[inp].keys()) == 1)
        dest_state = state.transitions[inp].keys()[0]
        if not inp in inputs_trans:
          idx = len(inputs_trans)
          inputs_trans[inp] = len(inputs_trans)

    print "Number of states: ",len(self.tokenizer.states)

    states = [ ]
    state_data = [ ]
    for i in range(len(self.tokenizer.states)):
      t_state = self.tokenizer.states[i]
      state =  [-1] * len(inputs_trans)
      if t_state.is_accepting:
        state.append(t_state.data.idx)
      else:
        state.append(-1)
      for direct_inp in t_state.transitions:
        dest_state = t_state.transitions[direct_inp].keys()[0]
        trans_inp = inputs_trans[direct_inp]
        assert(trans_inp < len(inputs_trans))
        state[trans_inp] = dest_state
      states.append(state)
      state_data.append([t_state.is_accepting,t_state.data])
    self.backend_class.generate_tokenizer_tables(inputs_trans,states,state_data,output_stream)
###########################################################

  def __insert_file(self,output_stream,file_name):
    for line in open(file_name):
       output_stream.write(line) 
        
  def generate(self):
    self.__sanity_check()
    print "Generating '%s'"%self.output_file_name

    output_stream = open(self.output_file_name,"w")

    self.__generate_symbols_tables(output_stream)
    self.__generate_tokenizer_tables(output_stream)

    filename = os.path.join(self.runtime_path,self.backend_class.leading_code)
    self.__insert_file(output_stream,filename)
    filename = os.path.join(self.runtime_path,self.backend_class.streams)
    self.__insert_file(output_stream,filename)
    filename = os.path.join(self.runtime_path,self.backend_class.tokenizer)
    self.__insert_file(output_stream,filename)
    filename = os.path.join(self.runtime_path,self.backend_class.trailing_code)
    self.__insert_file(output_stream,filename)

    output_stream.close()

  def __sanity_check(self):
    if self.output_file_name == None:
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

  def __tokenizer(self,tokens,grammar):
    if type(tokens) != type([]):
      raise TypeError("Tokens must be a list")
    lst = [ ]
    terminal_idx = {}
    not_used_symbols = [ ]
    used_symbols = [ ]
    used_types = { }
    for token in tokens:
      if type(token) != type([]):
        raise TypeError("Each single Token must be a list")
      if len(token) != 3:
        raise ValueError("Each token must be formed as [<TOKEN_LABEL>, <TOKEN_NFA>, <TOKEN_TYPE>] instead is '%s'"%(token))
      label = token[0]
      nfa = token[1]
      ttype = token[2]

      if label not in grammar.terminals and ttype != Ignore:
        not_used_symbols.append(label)
        continue

      if not label in terminal_idx:
        _id =  len(terminal_idx)
        terminal_idx[label] = _id

      used_types[ttype] = "YES"

      if type(label) != type(""):
        raise ValueError("Token label must be a string")

      if not isinstance(nfa,NFA):
        raise ValueError("Token nfa must be an NFA (is a '%s')"%nfa)

      if label[0] == "$":
        raise ValueError("Token '%s' is starting with '$', this is not allowed")

      token_data = TokenData(idx = _id, label = label, token_type = ttype)
      used_symbols.append(token_data)
      lst.append(NFA.clone(nfa,token_data))
    nfa = NFA.alternative(lst)
    dfa = DFA(nfa)
    if len(not_used_symbols) > 0:
      print "This grammar has %d unused defined tokens"%len(not_used_symbols)
    print "This grammar has %d used defined tokens"%len(used_symbols)
    print "DFA has %s states"%len(dfa.states)
    return dfa, used_symbols, used_types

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
    
    if dict_data.has_key("types"):
      other_types = dict_data["types"]
    else:
      other_types = []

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
        other_types = other_types,
        options = options)

def do_work():
  backend = CBackend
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
    "output_file": args.output,
    "backend": CBackend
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

