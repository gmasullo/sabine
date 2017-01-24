import argparse,os,sys,imp
from copy import deepcopy,copy
import GabrielLoader 
import operator
from Grammar import Grammar,PDA
from nfa import NFA
from dfa import DFA
from Ignore import Ignore

def generate_table(output_stream,name,values,n_cols=15,digits=9):
  output_stream.write("static int %s[%d] = {\n  "%(name,len(values)))
  ln = len(values)
  must_write_idx = True
  for i in range(ln):
    n = values[i]
    if must_write_idx:
      output_stream.write(" /* %04d */ "%i)
    must_write_idx = False
    output_stream.write("%*d"%(digits,n))
    if i < ln-1:
      output_stream.write(",")
    if i % n_cols == n_cols-1:
      output_stream.write("\n  ")
      must_write_idx = True
  output_stream.write("\n};\n")

class CBackend:
  def __init__(self):
    pass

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

#
#  def __generate_rules(self,rules,nonterminals_dict,output_stream):
#    output_stream.write("static struct { int rule_id; const char * descr;int n_right_symbol; int reduced_symbol; }\nsab_rules[] = {\n") 
#    for i in range(len(rules)):
#      rule = rules[i]
#      str = "  { "
#      str = str + " .rule_id = %d, "%i
#      str = str + " .descr = \"%s\", "%rule
#      #str = str + " .n_right_symbol = %d, "%len(rule.RH)
#      nonterm_id = nonterminals_dict[rule.LH]
#      #str = str + " .reduced_symbol = %d, "%nonterm_id
#      str = str + " },\n"
#      output_stream.write(str)
#    output_stream.write("};\n")
#
#    lhs = [ ]
#    rhs = [ ]
#    for rule in rules:
#      lhs.append(nonterminals_dict[rule.LH])
#      rhs.append(len(rule.RH))
#
#    self.__generate_table(output_stream,"sab_rules_lh_symbol",lhs)
#    self.__generate_table(output_stream,"sab_rules_rh_size",rhs)
#
#  def __update_min_max(self,value,min,max):
#    if value < min:
#      min = value
#    if value > max:
#      max = value
#    return min,max
#
#  def __create_state_row(self,
#      state,
#      nonterminals_dict,
#      terminals_dict,neg_inf):
#      
#    total_elements = (len(terminals_dict)+len(nonterminals_dict))
#
#    max_idx = -total_elements
#    min_idx = total_elements
#
#    vector = [neg_inf] * total_elements
#
#    for shift in state.shifts:
#      term = shift.symb
#      term_idx = terminals_dict[shift.symb]
#      assert(term_idx < total_elements)
#      assert(vector[term_idx] == neg_inf)
#      vector[term_idx] = shift.dest
#      min_idx, max_idx = self.__update_min_max(term_idx,min_idx,max_idx)
#
#    for reduce in state.reduces:
#      term = reduce.symb
#      term_idx = terminals_dict[reduce.symb]
#      assert(term_idx < total_elements)
#      assert(vector[term_idx] == neg_inf)
#      vector[term_idx] = -reduce.rule
#      min_idx, max_idx = self.__update_min_max(term_idx,min_idx,max_idx)
#
#    for goto in state.gotos:
#      term = goto.symb
#      term_idx = nonterminals_dict[goto.symb]
#      assert(term_idx < total_elements)
#      assert(vector[term_idx] == neg_inf)
#      vector[term_idx] = goto.dest
#      min_idx, max_idx = self.__update_min_max(term_idx,min_idx,max_idx)
#
#    if min_idx > max_idx:
#      return 0, []
#    vector = vector[min_idx:max_idx+1]
#    couples = [[0,vector[0],min_idx]]
#    idx = 1
#
#    while idx < len(vector):
#      if vector[idx] != neg_inf:
#        prev_couple  = couples[-1]
#        prev_couple[0] = idx - prev_couple[0]
#        couple = [idx, vector[idx], idx + min_idx  ] 
#        couples.append(couple)
#      idx = idx + 1
#
#    return min_idx,couples
#
#  def __check_consistency(self,
#      nonterminals_dict,terminals_dict,
#      states,sab_pact,sab_check,sab_table,sab_def_reduces,first=0,last=-1):
#    if last == -1:  
#      last = len(states)
#    else:
#      last = last + 1
#    for st_i in range(first,last):
#      state = states[st_i]
#      # check default reduce
#      if state.default != None:
#        assert(sab_def_reduces[st_i] == state.default.rule)
#
#      offset = sab_pact[st_i]
#      # check shifts
#      for shift in state.shifts:
#        symb = shift.symb
#        symb_idx = terminals_dict[symb]
#        idx = symb_idx + offset
#        assert(sab_check[idx] == symb_idx)
#        assert(sab_table[idx] == shift.dest)
#
#      # check reduce
#      for reduce in state.reduces:
#        symb = reduce.symb
#        symb_idx = terminals_dict[symb]
#        idx = symb_idx + offset
#        assert(sab_check[idx] == symb_idx)
#        assert(sab_table[idx] == -reduce.rule)
#
#      # check goto
#      for goto in state.gotos:
#        symb = goto.symb
#        symb_idx = nonterminals_dict[symb]
#        idx = symb_idx + offset
#           
#        assert(sab_check[idx] == symb_idx)
#        if sab_table[idx] != goto.dest:
#          print "State: ",st_i," idx: ",idx," value present: ", sab_table[idx]," value wanted: ",goto.dest
#        assert(sab_table[idx] == goto.dest)
#
#  def generate_reduce_function_proto(self,output_stream,functions):
#    for func in functions:
#      rules = functions[func]
#      func_proto = "void %s(sab_stack_element_t * ret"%func
#      rule_id = rules.keys()[0]
#      rule = rules[rule_id]
#      n_args = len(rule.RH)
#      for n in range(n_args):
#        func_proto = func_proto + ",sab_stack_element_t *"
#      func_proto = func_proto + ");\n"
#      output_stream.write(func_proto)
#      
#  def generate_reduce_function(self,output_stream,functions):
#    self.generate_reduce_function_proto(output_stream,functions)
#    output_stream.write("""
#void sab_reduce(sab_stack_element_t * ret, int rule, int n_elements, sab_stack_element_t * stack) {
#  switch(rule) {
#""")
#    for func in functions:
#      rules = functions[func]
#      for rule_id in rules:
#        rule = rules[rule_id]
#        n_args = len(rule.RH)
#        output_stream.write("    case %5d:"%rule.idx)
#        output_stream.write(" // %s\n"%rule)
#      func_call = "      %s(ret"%func
#      if n_args > 0:
#        for n in range(n_args):
#          func_call = func_call + ",&(stack[%d])"%n
#
#      func_call = func_call + ");\n"
#      output_stream.write(func_call);
#      output_stream.write("      break;\n")
#    output_stream.write("  };\n}\n")
#
#
##print "Reduced rule: ",rule,"-->",func," args: ",n_args,"    FUNC CALL:",func_call
#
#
#  def generate_parser_tables(self,
#      nonterminals,nonterminals_dict,
#      terminals,terminals_dict,
#      rules, states,output_stream):
#
#    # rules table
#    self.__generate_rules(rules,nonterminals_dict,output_stream)
#
#    neg_inf = -len(rules)-10
#    neg_inf_accept = neg_inf - 1
#    output_stream.write("enum { sab_neg_inf = %d, sab_neg_inf_accept = %d };\n"%(neg_inf,neg_inf_accept))
#    def_reduces = []
#    sab_pact = [ neg_inf ] * len(states)
#    sab_table = [ ]
#    sab_check = [ ]
#    sta = 0
#    for st_i in range(len(states)):
#      st = states[st_i]
#      assert(st_i == st.idx)
#
#      if st.default == None:
#        def_reduces.append(neg_inf)
#      else:
#        def_reduces.append(st.default.rule)
#
#      if st.accept != None:
#        assert(st.default == None)
#        def_reduces[-1] = neg_inf_accept
#
#      min_idx, state_couples = self.__create_state_row(st,nonterminals_dict,terminals_dict,neg_inf)
#
#      if len(state_couples) == 0:
#        sab_pact[st_i] = neg_inf
#        continue
#
#      offset = 0
#      found = False
#      while not found:
#        found = True
#        idx = offset
#        for couple in state_couples:
#          if idx >= len(sab_table):
#            break
#          if sab_table[idx] != neg_inf or sab_check[idx] == couple[2]:
#            found = False
#            offset = offset + 1
#            break
#          idx = idx + couple[0]
#
#      idx = offset
#      sab_pact[st_i] = offset - min_idx
#      for couple in state_couples:
#        if idx >= len(sab_table):
#          add = [ neg_inf ] * (idx - len(sab_table) + 1)
#          sab_table.extend(add)
#          sab_check.extend(add)
#        sab_table[idx] = couple[1]
#        sab_check[idx] = couple[2]
#
#        value = sab_check[sta]
#        for ii in range(sta,idx):
#          if sab_table[ii] == neg_inf:
#            sab_check[ii] = value 
#          value = value + 1
#        sta = idx
#        idx = idx + couple[0]
#      if False:
#        print "state %d, start at: %s"%(st_i,offset)
#        print "couples:",state_couples
#        print_debug_idx(sab_check)
#        print_debug_formatted(sab_check)
#        print_debug_formatted(sab_table)
#        self.__check_consistency(
#          nonterminals_dict,terminals_dict,
#          states,sab_pact,sab_check,sab_table,def_reduces,0,st_i)
#        
#    for i in range(len(sab_table)):
#      if sab_table[i] == neg_inf:
#        sab_check[i] = neg_inf
#
#    self.__check_consistency(
#        nonterminals_dict,terminals_dict,
#        states,sab_pact,sab_check,sab_table,def_reduces)
#    output_stream.write("enum { sab_table_size = %d };\n"%len(sab_table))
#    self.__generate_table(output_stream,"sab_def_reduces",def_reduces)
#    self.__generate_table(output_stream,"sab_table",sab_table)
#    self.__generate_table(output_stream,"sab_check",sab_check)
#    self.__generate_table(output_stream,"sab_pact",sab_pact)
#
#
#  def generate_tokenizer_tables(self,tknzr_name,input_trans,states,states_data,output_file):
#    output_file.write("// tokenizer: %s\n"%tknzr_name)
#    output_file.write("enum { sab_n_inputs = %s };\n"%(len(input_trans)))
#    input_trans_table = "static unsigned char sab_input_tr[] = {\n   "
#    for i in range(0,256):
#      if i in input_trans:
#        bit = "%3d,"%input_trans[i]
#      else:
#        bit = "-1,"
#      if i % 16 == 15:
#        bit = bit + "\n   "
#      input_trans_table = input_trans_table + bit
#    input_trans_table = input_trans_table + "};\n"
#    output_file.write(input_trans_table)
#
#    for idx in range(len(states)):
#      state = states[idx]
#      str = "static int s_%d[] = {\n  "%idx
#      ln = len(state)
#      for tr_i in range(ln):
#        dst = state[tr_i]
#        str = str + "%3d,"%dst
#        if tr_i % 32 == 31 and tr_i < ln-1:
#          str = str + "\n  "
#      str = str + "\n};\n"
#      output_file.write(str)
#
#    output_file.write("static int * sab_state_vector[] = {\n")
#    for idx in range(len(states)):
#      output_file.write("s_%d,"%idx)
#      if idx % 32 == 31:
#        output_file.write("\n")
#    output_file.write("};\n")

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
    def __init__(self,name,pda,terminals_idx):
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
          state.append(t_state.data.idx)
        else:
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
      self.states = states
      self.state_data = state_data
      self.input_trans = inputs_trans
      self.terminals_idx = terminals_idx

  def __init__(self,name,
      tokenizers,
      productions,#
      associativity,#
      rule_assoc,#
      type_manager,
      reducer,
      accept_action,
      other_types,
      symb_descr=None,options=None):
    self.__handle_options(options)
    grammar = Grammar(name,productions,associativity,rule_assoc,symb_descr=symb_descr)
    pda = PDA(grammar,trace_creation=False)

    self.__create_tokenizers(pda.terminals,tokenizers)
    self.terminals_idx["$end"] = len(self.terminals_idx)
    self.__prepare_path()


  def __create_tokenizers(self,grammar_terminals,tokenizers):
    self.tokenizers = {}
    self.terminals_idx = {}
    self.used_types = {}
    self.tokenizers_not_used_symbols = []
    self.tknzr_idx = {}

    self.tknzr_idx = { "$default": 0 }
    for name in tokenizers:
      if name != "$default":
        self.tknzr_idx[name] = len(self.tknzr_idx)

    dfas = {}

    print "Tokenizers:"
    for tok_name in tokenizers:
      dfas[tok_name] = self.__tokenizer(tok_name,tokenizers[tok_name],grammar_terminals)

    for dfa_name in dfas:
      dfa = dfas[dfa_name]
      self.tokenizers[dfa_name] = self.TokenizerTables(dfa_name,dfa,self.terminals_idx)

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
      self.f.write("\n#line %d \"generate_file\"\n"%(self.line_count))

    def __exit__(self,type,value,traceback):
      self.f.close()
      self.f = None

    def __enter__(self):
      self.f = open(self.name,"w")
      return self

    def close(self):
      if self.f != None:
        self.f.close()
        
  def __get_token_name(self,tok_name):
    if len(tok_name) == 1:
       return "sab_token_%d"%ord(tok_name)
    return "sab_token_%s"%tok_name

  def generate(self):
    self.__sanity_check()
    output_stream = open(self.output_file_name,"w")

    with self.OutputFile("hello.h") as output_stream:
      output_stream.write("#ifndef HELLO_H\n#define HELLO_H\n")
      filename = os.path.join(self.runtime_path,"definitions.h")
      output_stream.insert_file(filename)
      output_stream.write("enum tokens {\n")
      for t in sorted(self.terminals_idx.items(), key=operator.itemgetter(1)):
        token = t[0]
        if token != "$end":
          output_stream.write("  %s = %d,\n"%(self.__get_token_name(token),self.terminals_idx[token]))
        else:
          output_stream.write("  sab_eof = %d,\n"%(self.terminals_idx[token]))
      output_stream.write("};\n")
      output_stream.write("#endif // HELLO_H\n")

    with self.OutputFile(self.output_file_name) as output_stream:
      i = 0
      filename = os.path.join(self.runtime_path,"definitions.h")
      output_stream.insert_file(filename)
      filename = os.path.join(self.runtime_path,"leading.c")
      output_stream.insert_file(filename)

      for tok_name in self.tokenizers:
        tok = self.tokenizers[tok_name]
        output_stream.write("// tokenizer name: '%s'\n"%tok_name)
        t_name = "input_trans_%d"%i
        generate_table(output_stream,t_name,tok.input_trans_table)
        for idx in range(len(tok.states)):
          state_ori = tok.states[idx]
          t_name = "state_transictions_%d_%d"%(i,idx)
          generate_table(output_stream,t_name,state_ori)
        i = i + 1

      output_stream.write("enum tokens {\n")
      for t in sorted(self.terminals_idx.items(), key=operator.itemgetter(1)):
        token = t[0]
        if token != "$end":
          output_stream.write("  %s = %d,\n"%(self.__get_token_name(token),self.terminals_idx[token]))
        else:
          output_stream.write("  sab_eof = %d,\n"%(self.terminals_idx[token]))
      output_stream.write("};\n")

      output_stream.write("static struct token_description token_description[] =  {\n")
      for t in sorted(self.terminals_idx.items(), key=operator.itemgetter(1)):
        token = t[0]
        output_stream.write("  { .name = \"%s\" }, // token id: %d\n"%(token,self.terminals_idx[token]))
      output_stream.write("};\n")

      for couple in sorted(self.tknzr_idx.items(), key=operator.itemgetter(1)):
        tok = self.tokenizers[couple[0]]
        i = couple[1]
        output_stream.write("static int * sab_state_vectors_%d[] = {\n"%i)
        for idx in range(len(tok.states)):
          t_name = "state_transictions_%d_%d"%(i,idx)
          output_stream.write("  %s,"%t_name)
        output_stream.write("\n};\n")

      output_stream.write("static struct sab_tknzr_tables sab_tokenizers[] = {\n")
      for tok in sorted(self.tknzr_idx.items(), key=operator.itemgetter(1)):
        tok_tables = self.tokenizers[tok[0]]
        output_stream.write("{\n")
        output_stream.write("  .name = \"%s\",\n"%tok_tables.name)
        output_stream.write("  .n_inputs = %d,\n"%len(tok_tables.input_trans))
        output_stream.write("  .state_vectors = sab_state_vectors_%d,\n"%tok[1])
        output_stream.write("  .input_translation = input_trans_%d,\n"%tok[1])
        output_stream.write("},\n")
      output_stream.write("};\n")

      output_stream.write("struct sab_tknzr_tables * current_tknzr = &sab_tokenizers[0];\n")

      filename = os.path.join(self.runtime_path,"tokenizer.c")
      output_stream.insert_file(filename)


#self.__generate_parser_tables(output_stream)
#filename = os.path.join(self.runtime_path,self.backend_class.leading_code)
#    self.__insert_file(output_stream,filename)

#self.backend_class.generate_reduce_function(output_stream,self.reduce_functions)
#    filename = os.path.join(self.runtime_path,self.backend_class.streams)
#    self.__insert_file(output_stream,filename)
#    filename = os.path.join(self.runtime_path,self.backend_class.tokenizer)
#    self.__insert_file(output_stream,filename)
#    filename = os.path.join(self.runtime_path,self.backend_class.trailing_code)
#    self.__insert_file(output_stream,filename)

    output_stream.close()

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
    used_symbols = [ ]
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

      if label not in grammar_terminals and ttype != Ignore:
        self.tokenizers_not_used_symbols.append(label)
        continue

      if not label in self.terminals_idx:
        _id =  len(self.terminals_idx)
        self.terminals_idx[label] = _id

      self.used_types[ttype] = "YES"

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
        options = options)

def do_work():
#backend = CBackend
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

