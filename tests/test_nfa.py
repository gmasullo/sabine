import pytest,sys
from context import sabine
from sabine.nfa import NFA
from sabine.dfa import DFA, DescribingVisitor
import sabine.NFAlib as NFAlib

cpp_style_comment_tests = [
  "C++ style comment",
  NFAlib.cpp_style_comment(1234),
  [
    [ "asasasa //", False, None ],
    [ "// 12345", False, None ],
    [ "// 12345\n", True, 1234 ],
  ]
]

string_tests = [
  "String tests",
  NFA.string("AB",1234), 
  [ 
      [ "AB", True, 1234 ],
      [ "AC", False, None ] ,
      [ "ABCD", False, None ] 
  ]
]

quoted_string_tests = [
  "Quoted string stes",
  NFAlib.quoted_string(1234),
  [
      [ "\"hello\"", True, 1234 ],
      [ "a\"hello\"", False, None ],
      [ "ahello\"", False, None ],
      [ "ahello\"oioi", False, None ]
  ]
]

dot_tests = [
  "dot" ,
  NFAlib.dot("dot"),
  [
    ["1", True,   "dot"],
    ["2", True,   "dot"],
    ["9", True,   "dot"],
    ["a", True,   "dot"],
    ["z", True,   "dot"],
    ["A", True,   "dot"],
    ["Z", True,   "dot"],
    ["|", True,   "dot"],
    ["\n", False, None],
  ]
]

dot_tests_2 = [
  "dot 2" ,
  NFA.alternative([ 
      NFA.s("/*","hello") ,
      NFA.star(NFAlib.dot("dot"),"dot star")
      ]),
  [
    ["1", True,   "dot star"],
    ["12345", True,   "dot star"],
    ["/*", True,   "hello"],
    ["2", True,   "dot star"],
    ["9", True,   "dot star"],
    ["a", True,   "dot star"],
    ["z", True,   "dot star"],
    ["A", True,   "dot star"],
    ["Z", True,   "dot star"],
    ["|", True,   "dot star"],
    ["\n", False, None],
  ]
]

exclude_char_tests = [
  "exclude char set" ,
  NFAlib.exclude_char_set(["!"],"dot"),
  [
    ["1", True,   "dot"],
    ["2", True,   "dot"],
    ["9", True,   "dot"],
    ["a", True,   "dot"],
    ["z", True,   "dot"],
    ["A", True,   "dot"],
    ["|", True,   "dot"],
    ["\n", False, "dot"],
    ["o", True, "dot"],
    ["!", False, "dot"],
  ]
]

exclude_char_tests_2 = [
  "exclude char set" ,
  NFAlib.exclude_char_set(["!","\"",["A","Z"],["a","z"]],"dot"),
  [
    ["1", True,   "dot"],
    ["2", True,   "dot"],
    ["9", True,   "dot"],
    ["a", False,   "dot"],
    ["z", False,   "dot"],
    ["A", False,   "dot"],
    ["|", True,   "dot"],
    ["\"", False,   "dot"],
    ["\n", False, "dot"],
    ["o", False, "dot"],
    ["!", False, "dot"],
  ]
]

integer_const_tests = [
  "Integer constant tests",
  NFAlib.int_const("int const"),
  [
    ["0", True, "int const"],
    ["00", False, "int const"],
    ["1", True, "int const"],
    ["12", True, "int const"],
    ["123", True, "int const"],
    ["123l", True, "int const"],
    ["123ll", True, "int const"],
    ["123L", True, "int const"],
    ["123LL", True, "int const"],
    ["123LL", True, "int const"],
    ["123LLu", True, "int const"],
    ["123LLU", True, "int const"],

    ["123l", True, "int const"],
    ["123Ull", True, "int const"],
    ["123UL", True, "int const"],
    ["123ull", True, "int const"],
    ["123Ull", True, "int const"]
  ]
]

float_or_integer_const_tests = [
  "Float or Integer constant tests",
  NFA.alternative([
  NFAlib.int_const("int const"),
  NFAlib.float_const("float const")]),
  [
    ["0.", True, "float const"],
    ["1", True, "int const"],
    ["12", True, "int const"],
    ["123", True, "int const"],
    ["123l", True, "int const"],
    ["123ll", True, "int const"],
    ["123L", True, "int const"],
    ["123LL", True, "int const"],
    ["123LL", True, "int const"],
    ["123LLu", True, "int const"],
    ["123LLU", True, "int const"],

    ["123l", True, "int const"],
    ["123Ull", True, "int const"],
    ["123UL", True, "int const"],
    ["123ull", True, "int const"],
    ["123Ull", True, "int const"],
    ["1.0", True, "float const"],
    [".0", True, "float const"]
  ]
]

single_input_tests = [
  "Single input tests",
  NFA.single_input("a",1234),
  [ 
      [ "a", True, 1234 ],
      [ "A", False, None ] 
  ]
]

star_tests = [
  "Kleene star tests",
  NFA.star(NFA.string("abcd"),1234),
  [
    [ "abcd", True, 1234 ],
    [ "abdd", False, None ],
    [ "abcdabcd", True, 1234 ],
    [ "oabcdabcd", False, 1234 ]
  ]
]

star_tests_2 = [
  "Kleene star tests (using string)",
  NFA.star("abcd",1234),
  [
    [ "abcd", True, 1234 ],
    [ "abdd", False, None ],
    [ "abcdabcd", True, 1234 ],
    [ "oabcdabcd", False, 1234 ]
  ]
]

alternative_tests = [
  "Alternative tests",
  NFA.alternative([NFA.string("ab","AB"),NFA.string("bc","BC")]),
  [
    [ "ab", True, "AB" ],
    [ "bc", True, "BC" ],
    [ "aa", False, None ],
    [ "abc", False, None ]
  ]
]

alternative_tests_2 = [
  "Alternative tests",
  NFA.alternative([NFA.s("ab","AB"),NFA.s("bc","BC")]),
  [
    [ "ab", True, "AB" ],
    [ "bc", True, "BC" ],
    [ "aa", False, None ],
    [ "abc", False, None ]
  ]
]

sequence_tests = [
  "Sequence tests",
  NFA.sequence([NFA.string("ab"),NFA.string("CD")],"RECON"),
  [
    [ "abCD", True, "RECON" ],
    [ "ab", False, None ],
    [ "abC", False, None ],
    [ "abCDa", False, None ]
  ]
]

sequence_tests_2 = [
  "Sequence tests",
  NFA.sequence(["ab","CD"],"RECON"),
  [
    [ "abCD", True, "RECON" ],
    [ "ab", False, None ],
    [ "abC", False, None ],
    [ "abCDa", False, None ]
  ]
]

char_set_tests_1 = [
  "Char set tests",
  NFA.chars_set([["a","z"]],"RECON"),
  [
    [ "a", True, "RECON" ],
    [ "z", True, "RECON" ],
    [ "aa", False, None ],
    [ "A", False, None ]
  ]
]

char_set_tests_2 = [
  "Char set tests",
  NFA.chars_set([["a","z"],["A","Z"], "_"],"RECON"),
  [
    [ "a", True, "RECON" ],
    [ "z", True, "RECON" ],
    [ "aa", False, None ],
    [ "A", True, "RECON" ],
    [ "Z", True, "RECON" ],
    [ "_", True, "RECON" ],
    [ "$", False, None ]
  ]
]

optional_tests = [
  "Optional tests",
  NFA.optional(NFA.string("ab"),"RECON"),
  [
    [ "", True, "RECON" ],
    [ "ab", True, "RECON" ],
    [ "aabb", False, None ],
  ]
]

optional_tests_2 = [
  "Optional tests",
  NFA.optional("ab","RECON"),
  [
    [ "", True, "RECON" ],
    [ "ab", True, "RECON" ],
    [ "aabb", False, None ],
  ]
]

group_1 = [
  "Option in a sequence",
  NFA.sequence( [NFA.string("ab"),NFA.optional(NFA.string("AB")),NFA.string("CD")],"RECON"),
  [
    [ "abABCD", True, "RECON" ],
    [ "abCD", True, "RECON" ],
    [ "abABABCD", False, None ]
  ]
]

group_2 = [
  "Star in a sequence",
  NFA.sequence( [NFA.string("ab"),NFA.star("AB"),NFA.string("CD")],"RECON"),
  [
    [ "abABCD", True, "RECON" ],
    [ "abCD", True, "RECON" ],
    [ "abABaABCD", False, None ]
  ]
]

indentifier_tests = [
  "Matching an indetifier",
  NFA.sequence([
    NFA.chars_set([["a","z"],["A","Z"], "_"]),
    NFA.star(NFA.chars_set([["a","z"],["A","Z"], ["0","9"],"_"]))], "IDENTIFIER"),
  [
    [ "aaabb_1", True, "IDENTIFIER" ],
    [ "1_ident_1", False, None ],
    [ "_", True, "IDENTIFIER" ],
  ]
]

c_identifier_tests  = [
  "Matching an indetifier",
  NFA.c_identifier("IDENTIFIER"),
  [
    [ "aaabb_1", True, "IDENTIFIER" ],
    [ "1_ident_1", False, None ],
    [ "_", True, "IDENTIFIER" ],
    [ "_abbba", True, "IDENTIFIER" ],
  ]
]

predefined_alnum_tests = [
  "Predefined character set 'alnum'",
  NFA.alnum(1),
  [
    [ "0", True, 1 ],
    [ "1", True, 1 ],
    [ "2", True, 1 ],
    [ "3", True, 1 ],
    [ "4", True, 1 ],
    [ "5", True, 1 ],
    [ "6", True, 1 ],
    [ "7", True, 1 ],
    [ "8", True, 1 ],
    [ "9", True, 1 ],

    [ "a", True, 1 ],
    [ "b", True, 1 ],
    [ "c", True, 1 ],
    [ "d", True, 1 ],
    [ "e", True, 1 ],
    [ "f", True, 1 ],
    [ "g", True, 1 ],
    [ "h", True, 1 ],
    [ "i", True, 1 ],
    [ "j", True, 1 ],
    [ "k", True, 1 ],
    [ "l", True, 1 ],
    [ "m", True, 1 ],
    [ "n", True, 1 ],
    [ "o", True, 1 ],
    [ "p", True, 1 ],
    [ "q", True, 1 ],
    [ "r", True, 1 ],
    [ "s", True, 1 ],
    [ "t", True, 1 ],
    [ "u", True, 1 ],
    [ "V", True, 1 ],
    [ "x", True, 1 ],
    [ "y", True, 1 ],
    [ "w", True, 1 ],
    [ "z", True, 1 ],
  ]
]



c_keywords_and_identifier_tests = [
  "C language keywords and idenfier",
  NFA.alternative([
   NFA.string("auto", "auto"),
   NFA.string("break", "break"),
   NFA.string("case", "case"),
   NFA.string("char", "char"),
   NFA.string("const", "const"),
   NFA.string("continue", "continue"),
   NFA.string("default", "default"),
   NFA.string("do", "do"),
   NFA.string("double", "double"),
   NFA.string("else", "else"),
   NFA.string("enum", "enum"),
   NFA.string("extern", "extern"),
   NFA.string("float", "float"),
   NFA.string("for", "for"),
   NFA.string("goto", "goto"),
   NFA.string("if", "if"),
   NFA.string("inline", "inline"),
   NFA.string("int", "int"),
   NFA.string("long", "long"),
   NFA.string("register", "register"),
   NFA.string("restrict", "restrict"),
   NFA.string("return", "return"),
   NFA.string("short", "short"),
   NFA.string("signed", "signed"),
   NFA.string("sizeof", "sizeof"),
   NFA.string("static", "static"),
   NFA.string("struct", "struct"),
   NFA.string("switch", "switch"),
   NFA.string("typedef", "typedef"),
   NFA.string("union", "union"),
   NFA.string("unsigned", "unsigned"),
   NFA.string("void", "void"),
   NFA.string("volatile", "volatile"),
   NFA.string("while", "while"),
   NFA.string("_Alignas", "_Alignas"),
   NFA.string("_Alignof", "_Alignof"),
   NFA.string("_Atomic", "_Atomic"),
   NFA.string("_Bool", "_Bool"),
   NFA.string("_Complex", "_Complex"),
   NFA.string("_Generic", "_Generic"),
   NFA.string("_Imaginary", "_Imaginary"),
   NFA.string("_Noreturn", "_Noreturn"),
   NFA.string("_Static_assert", "_Static_assert"),
   NFA.string("_Thread_local", "_Thread_local"),
   NFA.string("__func__", "__func__"),
   NFA.c_identifier("IDENTIF"),
  ]),
  [
     [ "union", True, "union" ],
     [ "variable_1", True, "IDENTIF" ],
     [ "double", True, "double" ]
  ]
]




all_groups = [ 
 [ "string_tests", string_tests ],
 [ "single_input_tests", single_input_tests ],
 [ "star_tests", star_tests ],
 [ "alternative_tests", alternative_tests ],
 [ "sequence_tests", sequence_tests ],
 [ "optional_tests", optional_tests ],
 [ "char_set_tests_1", char_set_tests_1 ],
 [ "char_set_tests_2", char_set_tests_2 ],
 [ "group_1", group_1 ],
 [ "group_2", group_2 ],
 [ "indentifier_tests", indentifier_tests ],
 [ "star_tests_2", star_tests_2 ],
 [ "alternative_tests_2", alternative_tests_2 ],
 [ "sequence_tests_2", sequence_tests_2 ],
 [ "optional_tests_2", optional_tests_2 ],
 [ "c_identifier_tests", c_identifier_tests ],
 [ "predefined_alnum_tests", predefined_alnum_tests ],
 [ "c_keywords_and_identifier_tests", c_keywords_and_identifier_tests ],
 [ "integer_const_tests", integer_const_tests ],
 [ "float_or_integer_const_tests", float_or_integer_const_tests ],
 [ "dot_tests", dot_tests ],
 [ "dot_tests_2", dot_tests_2 ],
 [ "exclude_char_tests", exclude_char_tests ],
 [ "exclude_char_tests_2", exclude_char_tests_2 ],
 [ "quoted_string_tests", quoted_string_tests ],
 [ "cpp_style_comment_tests", cpp_style_comment_tests ]
]

def util_generate_tests():
    for t in all_groups:
      array_name = t[0]
      func_name = "test_%s"%t[0]
      test_data = t[1]
      test_group_descr = test_data[0]
      test_nfa = test_data[1]
      test_cases = test_data[2]
      n = 0
      for inp in test_cases:
        input_string = inp[0]
        expected_accept = inp[0]
        print ("def %s_nfa_%d():"%(func_name,n))
        print ('  """%s - input %d"""'%(test_group_descr,n))
        print ("  assert_nfa_accept(%s[1], %s[2][%d][0], %s[2][%d][1], %s[2][%d][2])"%(array_name,array_name,n,array_name,n,array_name,n))
        print ("def %s_dfa_%d():"%(func_name,n))
        print ('  """%s - input %d"""'%(test_group_descr,n))
        print ("  assert_dfa_accept(%s[1], %s[2][%d][0], %s[2][%d][1], %s[2][%d][2])"%(array_name,array_name,n,array_name,n,array_name,n))
        n = n + 1

#util_generate_tests()

def assert_nfa_accept(nfa,input_string,expected_accept,expected_data):
  ret = nfa.run(input_string)
  actual_accept = ret[0]
  actual_data  = ret[1]
  assert actual_accept == expected_accept
  if expected_accept:
      assert actual_data[0] == expected_data

def assert_dfa_accept(nfa,input_string,expected_accept,expected_data):
  dfa = DFA(nfa)
  ret = dfa.run(input_string)
  actual_accept = ret[0]
  actual_data  = ret[1]
  assert actual_accept == expected_accept
  if expected_accept:
      assert actual_data[0] == expected_data


def test_string_tests_nfa_0():
  """String tests - input 0"""
  assert_nfa_accept(string_tests[1], string_tests[2][0][0], string_tests[2][0][1], string_tests[2][0][2])
def test_string_tests_dfa_0():
  """String tests - input 0"""
  assert_dfa_accept(string_tests[1], string_tests[2][0][0], string_tests[2][0][1], string_tests[2][0][2])
def test_string_tests_nfa_1():
  """String tests - input 1"""
  assert_nfa_accept(string_tests[1], string_tests[2][1][0], string_tests[2][1][1], string_tests[2][1][2])
def test_string_tests_dfa_1():
  """String tests - input 1"""
  assert_dfa_accept(string_tests[1], string_tests[2][1][0], string_tests[2][1][1], string_tests[2][1][2])
def test_string_tests_nfa_2():
  """String tests - input 2"""
  assert_nfa_accept(string_tests[1], string_tests[2][2][0], string_tests[2][2][1], string_tests[2][2][2])
def test_string_tests_dfa_2():
  """String tests - input 2"""
  assert_dfa_accept(string_tests[1], string_tests[2][2][0], string_tests[2][2][1], string_tests[2][2][2])
def test_single_input_tests_nfa_0():
  """Single input tests - input 0"""
  assert_nfa_accept(single_input_tests[1], single_input_tests[2][0][0], single_input_tests[2][0][1], single_input_tests[2][0][2])
def test_single_input_tests_dfa_0():
  """Single input tests - input 0"""
  assert_dfa_accept(single_input_tests[1], single_input_tests[2][0][0], single_input_tests[2][0][1], single_input_tests[2][0][2])
def test_single_input_tests_nfa_1():
  """Single input tests - input 1"""
  assert_nfa_accept(single_input_tests[1], single_input_tests[2][1][0], single_input_tests[2][1][1], single_input_tests[2][1][2])
def test_single_input_tests_dfa_1():
  """Single input tests - input 1"""
  assert_dfa_accept(single_input_tests[1], single_input_tests[2][1][0], single_input_tests[2][1][1], single_input_tests[2][1][2])
def test_star_tests_nfa_0():
  """Kleene star tests - input 0"""
  assert_nfa_accept(star_tests[1], star_tests[2][0][0], star_tests[2][0][1], star_tests[2][0][2])
def test_star_tests_dfa_0():
  """Kleene star tests - input 0"""
  assert_dfa_accept(star_tests[1], star_tests[2][0][0], star_tests[2][0][1], star_tests[2][0][2])
def test_star_tests_nfa_1():
  """Kleene star tests - input 1"""
  assert_nfa_accept(star_tests[1], star_tests[2][1][0], star_tests[2][1][1], star_tests[2][1][2])
def test_star_tests_dfa_1():
  """Kleene star tests - input 1"""
  assert_dfa_accept(star_tests[1], star_tests[2][1][0], star_tests[2][1][1], star_tests[2][1][2])
def test_star_tests_nfa_2():
  """Kleene star tests - input 2"""
  assert_nfa_accept(star_tests[1], star_tests[2][2][0], star_tests[2][2][1], star_tests[2][2][2])
def test_star_tests_dfa_2():
  """Kleene star tests - input 2"""
  assert_dfa_accept(star_tests[1], star_tests[2][2][0], star_tests[2][2][1], star_tests[2][2][2])
def test_star_tests_nfa_3():
  """Kleene star tests - input 3"""
  assert_nfa_accept(star_tests[1], star_tests[2][3][0], star_tests[2][3][1], star_tests[2][3][2])
def test_star_tests_dfa_3():
  """Kleene star tests - input 3"""
  assert_dfa_accept(star_tests[1], star_tests[2][3][0], star_tests[2][3][1], star_tests[2][3][2])
def test_alternative_tests_nfa_0():
  """Alternative tests - input 0"""
  assert_nfa_accept(alternative_tests[1], alternative_tests[2][0][0], alternative_tests[2][0][1], alternative_tests[2][0][2])
def test_alternative_tests_dfa_0():
  """Alternative tests - input 0"""
  assert_dfa_accept(alternative_tests[1], alternative_tests[2][0][0], alternative_tests[2][0][1], alternative_tests[2][0][2])
def test_alternative_tests_nfa_1():
  """Alternative tests - input 1"""
  assert_nfa_accept(alternative_tests[1], alternative_tests[2][1][0], alternative_tests[2][1][1], alternative_tests[2][1][2])
def test_alternative_tests_dfa_1():
  """Alternative tests - input 1"""
  assert_dfa_accept(alternative_tests[1], alternative_tests[2][1][0], alternative_tests[2][1][1], alternative_tests[2][1][2])
def test_alternative_tests_nfa_2():
  """Alternative tests - input 2"""
  assert_nfa_accept(alternative_tests[1], alternative_tests[2][2][0], alternative_tests[2][2][1], alternative_tests[2][2][2])
def test_alternative_tests_dfa_2():
  """Alternative tests - input 2"""
  assert_dfa_accept(alternative_tests[1], alternative_tests[2][2][0], alternative_tests[2][2][1], alternative_tests[2][2][2])
def test_alternative_tests_nfa_3():
  """Alternative tests - input 3"""
  assert_nfa_accept(alternative_tests[1], alternative_tests[2][3][0], alternative_tests[2][3][1], alternative_tests[2][3][2])
def test_alternative_tests_dfa_3():
  """Alternative tests - input 3"""
  assert_dfa_accept(alternative_tests[1], alternative_tests[2][3][0], alternative_tests[2][3][1], alternative_tests[2][3][2])
def test_sequence_tests_nfa_0():
  """Sequence tests - input 0"""
  assert_nfa_accept(sequence_tests[1], sequence_tests[2][0][0], sequence_tests[2][0][1], sequence_tests[2][0][2])
def test_sequence_tests_dfa_0():
  """Sequence tests - input 0"""
  assert_dfa_accept(sequence_tests[1], sequence_tests[2][0][0], sequence_tests[2][0][1], sequence_tests[2][0][2])
def test_sequence_tests_nfa_1():
  """Sequence tests - input 1"""
  assert_nfa_accept(sequence_tests[1], sequence_tests[2][1][0], sequence_tests[2][1][1], sequence_tests[2][1][2])
def test_sequence_tests_dfa_1():
  """Sequence tests - input 1"""
  assert_dfa_accept(sequence_tests[1], sequence_tests[2][1][0], sequence_tests[2][1][1], sequence_tests[2][1][2])
def test_sequence_tests_nfa_2():
  """Sequence tests - input 2"""
  assert_nfa_accept(sequence_tests[1], sequence_tests[2][2][0], sequence_tests[2][2][1], sequence_tests[2][2][2])
def test_sequence_tests_dfa_2():
  """Sequence tests - input 2"""
  assert_dfa_accept(sequence_tests[1], sequence_tests[2][2][0], sequence_tests[2][2][1], sequence_tests[2][2][2])
def test_sequence_tests_nfa_3():
  """Sequence tests - input 3"""
  assert_nfa_accept(sequence_tests[1], sequence_tests[2][3][0], sequence_tests[2][3][1], sequence_tests[2][3][2])
def test_sequence_tests_dfa_3():
  """Sequence tests - input 3"""
  assert_dfa_accept(sequence_tests[1], sequence_tests[2][3][0], sequence_tests[2][3][1], sequence_tests[2][3][2])
def test_optional_tests_nfa_0():
  """Optional tests - input 0"""
  assert_nfa_accept(optional_tests[1], optional_tests[2][0][0], optional_tests[2][0][1], optional_tests[2][0][2])
def test_optional_tests_dfa_0():
  """Optional tests - input 0"""
  assert_dfa_accept(optional_tests[1], optional_tests[2][0][0], optional_tests[2][0][1], optional_tests[2][0][2])
def test_optional_tests_nfa_1():
  """Optional tests - input 1"""
  assert_nfa_accept(optional_tests[1], optional_tests[2][1][0], optional_tests[2][1][1], optional_tests[2][1][2])
def test_optional_tests_dfa_1():
  """Optional tests - input 1"""
  assert_dfa_accept(optional_tests[1], optional_tests[2][1][0], optional_tests[2][1][1], optional_tests[2][1][2])
def test_optional_tests_nfa_2():
  """Optional tests - input 2"""
  assert_nfa_accept(optional_tests[1], optional_tests[2][2][0], optional_tests[2][2][1], optional_tests[2][2][2])
def test_optional_tests_dfa_2():
  """Optional tests - input 2"""
  assert_dfa_accept(optional_tests[1], optional_tests[2][2][0], optional_tests[2][2][1], optional_tests[2][2][2])
def test_char_set_tests_1_nfa_0():
  """Char set tests - input 0"""
  assert_nfa_accept(char_set_tests_1[1], char_set_tests_1[2][0][0], char_set_tests_1[2][0][1], char_set_tests_1[2][0][2])
def test_char_set_tests_1_dfa_0():
  """Char set tests - input 0"""
  assert_dfa_accept(char_set_tests_1[1], char_set_tests_1[2][0][0], char_set_tests_1[2][0][1], char_set_tests_1[2][0][2])
def test_char_set_tests_1_nfa_1():
  """Char set tests - input 1"""
  assert_nfa_accept(char_set_tests_1[1], char_set_tests_1[2][1][0], char_set_tests_1[2][1][1], char_set_tests_1[2][1][2])
def test_char_set_tests_1_dfa_1():
  """Char set tests - input 1"""
  assert_dfa_accept(char_set_tests_1[1], char_set_tests_1[2][1][0], char_set_tests_1[2][1][1], char_set_tests_1[2][1][2])
def test_char_set_tests_1_nfa_2():
  """Char set tests - input 2"""
  assert_nfa_accept(char_set_tests_1[1], char_set_tests_1[2][2][0], char_set_tests_1[2][2][1], char_set_tests_1[2][2][2])
def test_char_set_tests_1_dfa_2():
  """Char set tests - input 2"""
  assert_dfa_accept(char_set_tests_1[1], char_set_tests_1[2][2][0], char_set_tests_1[2][2][1], char_set_tests_1[2][2][2])
def test_char_set_tests_1_nfa_3():
  """Char set tests - input 3"""
  assert_nfa_accept(char_set_tests_1[1], char_set_tests_1[2][3][0], char_set_tests_1[2][3][1], char_set_tests_1[2][3][2])
def test_char_set_tests_1_dfa_3():
  """Char set tests - input 3"""
  assert_dfa_accept(char_set_tests_1[1], char_set_tests_1[2][3][0], char_set_tests_1[2][3][1], char_set_tests_1[2][3][2])
def test_char_set_tests_2_nfa_0():
  """Char set tests - input 0"""
  assert_nfa_accept(char_set_tests_2[1], char_set_tests_2[2][0][0], char_set_tests_2[2][0][1], char_set_tests_2[2][0][2])
def test_char_set_tests_2_dfa_0():
  """Char set tests - input 0"""
  assert_dfa_accept(char_set_tests_2[1], char_set_tests_2[2][0][0], char_set_tests_2[2][0][1], char_set_tests_2[2][0][2])
def test_char_set_tests_2_nfa_1():
  """Char set tests - input 1"""
  assert_nfa_accept(char_set_tests_2[1], char_set_tests_2[2][1][0], char_set_tests_2[2][1][1], char_set_tests_2[2][1][2])
def test_char_set_tests_2_dfa_1():
  """Char set tests - input 1"""
  assert_dfa_accept(char_set_tests_2[1], char_set_tests_2[2][1][0], char_set_tests_2[2][1][1], char_set_tests_2[2][1][2])
def test_char_set_tests_2_nfa_2():
  """Char set tests - input 2"""
  assert_nfa_accept(char_set_tests_2[1], char_set_tests_2[2][2][0], char_set_tests_2[2][2][1], char_set_tests_2[2][2][2])
def test_char_set_tests_2_dfa_2():
  """Char set tests - input 2"""
  assert_dfa_accept(char_set_tests_2[1], char_set_tests_2[2][2][0], char_set_tests_2[2][2][1], char_set_tests_2[2][2][2])
def test_char_set_tests_2_nfa_3():
  """Char set tests - input 3"""
  assert_nfa_accept(char_set_tests_2[1], char_set_tests_2[2][3][0], char_set_tests_2[2][3][1], char_set_tests_2[2][3][2])
def test_char_set_tests_2_dfa_3():
  """Char set tests - input 3"""
  assert_dfa_accept(char_set_tests_2[1], char_set_tests_2[2][3][0], char_set_tests_2[2][3][1], char_set_tests_2[2][3][2])
def test_char_set_tests_2_nfa_4():
  """Char set tests - input 4"""
  assert_nfa_accept(char_set_tests_2[1], char_set_tests_2[2][4][0], char_set_tests_2[2][4][1], char_set_tests_2[2][4][2])
def test_char_set_tests_2_dfa_4():
  """Char set tests - input 4"""
  assert_dfa_accept(char_set_tests_2[1], char_set_tests_2[2][4][0], char_set_tests_2[2][4][1], char_set_tests_2[2][4][2])
def test_char_set_tests_2_nfa_5():
  """Char set tests - input 5"""
  assert_nfa_accept(char_set_tests_2[1], char_set_tests_2[2][5][0], char_set_tests_2[2][5][1], char_set_tests_2[2][5][2])
def test_char_set_tests_2_dfa_5():
  """Char set tests - input 5"""
  assert_dfa_accept(char_set_tests_2[1], char_set_tests_2[2][5][0], char_set_tests_2[2][5][1], char_set_tests_2[2][5][2])
def test_char_set_tests_2_nfa_6():
  """Char set tests - input 6"""
  assert_nfa_accept(char_set_tests_2[1], char_set_tests_2[2][6][0], char_set_tests_2[2][6][1], char_set_tests_2[2][6][2])
def test_char_set_tests_2_dfa_6():
  """Char set tests - input 6"""
  assert_dfa_accept(char_set_tests_2[1], char_set_tests_2[2][6][0], char_set_tests_2[2][6][1], char_set_tests_2[2][6][2])
def test_group_1_nfa_0():
  """Option in a sequence - input 0"""
  assert_nfa_accept(group_1[1], group_1[2][0][0], group_1[2][0][1], group_1[2][0][2])
def test_group_1_dfa_0():
  """Option in a sequence - input 0"""
  assert_dfa_accept(group_1[1], group_1[2][0][0], group_1[2][0][1], group_1[2][0][2])
def test_group_1_nfa_1():
  """Option in a sequence - input 1"""
  assert_nfa_accept(group_1[1], group_1[2][1][0], group_1[2][1][1], group_1[2][1][2])
def test_group_1_dfa_1():
  """Option in a sequence - input 1"""
  assert_dfa_accept(group_1[1], group_1[2][1][0], group_1[2][1][1], group_1[2][1][2])
def test_group_1_nfa_2():
  """Option in a sequence - input 2"""
  assert_nfa_accept(group_1[1], group_1[2][2][0], group_1[2][2][1], group_1[2][2][2])
def test_group_1_dfa_2():
  """Option in a sequence - input 2"""
  assert_dfa_accept(group_1[1], group_1[2][2][0], group_1[2][2][1], group_1[2][2][2])
def test_group_2_nfa_0():
  """Star in a sequence - input 0"""
  assert_nfa_accept(group_2[1], group_2[2][0][0], group_2[2][0][1], group_2[2][0][2])
def test_group_2_dfa_0():
  """Star in a sequence - input 0"""
  assert_dfa_accept(group_2[1], group_2[2][0][0], group_2[2][0][1], group_2[2][0][2])
def test_group_2_nfa_1():
  """Star in a sequence - input 1"""
  assert_nfa_accept(group_2[1], group_2[2][1][0], group_2[2][1][1], group_2[2][1][2])
def test_group_2_dfa_1():
  """Star in a sequence - input 1"""
  assert_dfa_accept(group_2[1], group_2[2][1][0], group_2[2][1][1], group_2[2][1][2])
def test_group_2_nfa_2():
  """Star in a sequence - input 2"""
  assert_nfa_accept(group_2[1], group_2[2][2][0], group_2[2][2][1], group_2[2][2][2])
def test_group_2_dfa_2():
  """Star in a sequence - input 2"""
  assert_dfa_accept(group_2[1], group_2[2][2][0], group_2[2][2][1], group_2[2][2][2])
def test_indentifier_tests_nfa_0():
  """Matching an indetifier - input 0"""
  assert_nfa_accept(indentifier_tests[1], indentifier_tests[2][0][0], indentifier_tests[2][0][1], indentifier_tests[2][0][2])
def test_indentifier_tests_dfa_0():
  """Matching an indetifier - input 0"""
  assert_dfa_accept(indentifier_tests[1], indentifier_tests[2][0][0], indentifier_tests[2][0][1], indentifier_tests[2][0][2])
def test_indentifier_tests_nfa_1():
  """Matching an indetifier - input 1"""
  assert_nfa_accept(indentifier_tests[1], indentifier_tests[2][1][0], indentifier_tests[2][1][1], indentifier_tests[2][1][2])
def test_indentifier_tests_dfa_1():
  """Matching an indetifier - input 1"""
  assert_dfa_accept(indentifier_tests[1], indentifier_tests[2][1][0], indentifier_tests[2][1][1], indentifier_tests[2][1][2])
def test_indentifier_tests_nfa_2():
  """Matching an indetifier - input 2"""
  assert_nfa_accept(indentifier_tests[1], indentifier_tests[2][2][0], indentifier_tests[2][2][1], indentifier_tests[2][2][2])
def test_indentifier_tests_dfa_2():
  """Matching an indetifier - input 2"""
  assert_dfa_accept(indentifier_tests[1], indentifier_tests[2][2][0], indentifier_tests[2][2][1], indentifier_tests[2][2][2])
def test_star_tests_2_nfa_0():
  """Kleene star tests (using string) - input 0"""
  assert_nfa_accept(star_tests_2[1], star_tests_2[2][0][0], star_tests_2[2][0][1], star_tests_2[2][0][2])
def test_star_tests_2_dfa_0():
  """Kleene star tests (using string) - input 0"""
  assert_dfa_accept(star_tests_2[1], star_tests_2[2][0][0], star_tests_2[2][0][1], star_tests_2[2][0][2])
def test_star_tests_2_nfa_1():
  """Kleene star tests (using string) - input 1"""
  assert_nfa_accept(star_tests_2[1], star_tests_2[2][1][0], star_tests_2[2][1][1], star_tests_2[2][1][2])
def test_star_tests_2_dfa_1():
  """Kleene star tests (using string) - input 1"""
  assert_dfa_accept(star_tests_2[1], star_tests_2[2][1][0], star_tests_2[2][1][1], star_tests_2[2][1][2])
def test_star_tests_2_nfa_2():
  """Kleene star tests (using string) - input 2"""
  assert_nfa_accept(star_tests_2[1], star_tests_2[2][2][0], star_tests_2[2][2][1], star_tests_2[2][2][2])
def test_star_tests_2_dfa_2():
  """Kleene star tests (using string) - input 2"""
  assert_dfa_accept(star_tests_2[1], star_tests_2[2][2][0], star_tests_2[2][2][1], star_tests_2[2][2][2])
def test_star_tests_2_nfa_3():
  """Kleene star tests (using string) - input 3"""
  assert_nfa_accept(star_tests_2[1], star_tests_2[2][3][0], star_tests_2[2][3][1], star_tests_2[2][3][2])
def test_star_tests_2_dfa_3():
  """Kleene star tests (using string) - input 3"""
  assert_dfa_accept(star_tests_2[1], star_tests_2[2][3][0], star_tests_2[2][3][1], star_tests_2[2][3][2])
def test_alternative_tests_2_nfa_0():
  """Alternative tests - input 0"""
  assert_nfa_accept(alternative_tests_2[1], alternative_tests_2[2][0][0], alternative_tests_2[2][0][1], alternative_tests_2[2][0][2])
def test_alternative_tests_2_dfa_0():
  """Alternative tests - input 0"""
  assert_dfa_accept(alternative_tests_2[1], alternative_tests_2[2][0][0], alternative_tests_2[2][0][1], alternative_tests_2[2][0][2])
def test_alternative_tests_2_nfa_1():
  """Alternative tests - input 1"""
  assert_nfa_accept(alternative_tests_2[1], alternative_tests_2[2][1][0], alternative_tests_2[2][1][1], alternative_tests_2[2][1][2])
def test_alternative_tests_2_dfa_1():
  """Alternative tests - input 1"""
  assert_dfa_accept(alternative_tests_2[1], alternative_tests_2[2][1][0], alternative_tests_2[2][1][1], alternative_tests_2[2][1][2])
def test_alternative_tests_2_nfa_2():
  """Alternative tests - input 2"""
  assert_nfa_accept(alternative_tests_2[1], alternative_tests_2[2][2][0], alternative_tests_2[2][2][1], alternative_tests_2[2][2][2])
def test_alternative_tests_2_dfa_2():
  """Alternative tests - input 2"""
  assert_dfa_accept(alternative_tests_2[1], alternative_tests_2[2][2][0], alternative_tests_2[2][2][1], alternative_tests_2[2][2][2])
def test_alternative_tests_2_nfa_3():
  """Alternative tests - input 3"""
  assert_nfa_accept(alternative_tests_2[1], alternative_tests_2[2][3][0], alternative_tests_2[2][3][1], alternative_tests_2[2][3][2])
def test_alternative_tests_2_dfa_3():
  """Alternative tests - input 3"""
  assert_dfa_accept(alternative_tests_2[1], alternative_tests_2[2][3][0], alternative_tests_2[2][3][1], alternative_tests_2[2][3][2])
def test_sequence_tests_2_nfa_0():
  """Sequence tests - input 0"""
  assert_nfa_accept(sequence_tests_2[1], sequence_tests_2[2][0][0], sequence_tests_2[2][0][1], sequence_tests_2[2][0][2])
def test_sequence_tests_2_dfa_0():
  """Sequence tests - input 0"""
  assert_dfa_accept(sequence_tests_2[1], sequence_tests_2[2][0][0], sequence_tests_2[2][0][1], sequence_tests_2[2][0][2])
def test_sequence_tests_2_nfa_1():
  """Sequence tests - input 1"""
  assert_nfa_accept(sequence_tests_2[1], sequence_tests_2[2][1][0], sequence_tests_2[2][1][1], sequence_tests_2[2][1][2])
def test_sequence_tests_2_dfa_1():
  """Sequence tests - input 1"""
  assert_dfa_accept(sequence_tests_2[1], sequence_tests_2[2][1][0], sequence_tests_2[2][1][1], sequence_tests_2[2][1][2])
def test_sequence_tests_2_nfa_2():
  """Sequence tests - input 2"""
  assert_nfa_accept(sequence_tests_2[1], sequence_tests_2[2][2][0], sequence_tests_2[2][2][1], sequence_tests_2[2][2][2])
def test_sequence_tests_2_dfa_2():
  """Sequence tests - input 2"""
  assert_dfa_accept(sequence_tests_2[1], sequence_tests_2[2][2][0], sequence_tests_2[2][2][1], sequence_tests_2[2][2][2])
def test_sequence_tests_2_nfa_3():
  """Sequence tests - input 3"""
  assert_nfa_accept(sequence_tests_2[1], sequence_tests_2[2][3][0], sequence_tests_2[2][3][1], sequence_tests_2[2][3][2])
def test_sequence_tests_2_dfa_3():
  """Sequence tests - input 3"""
  assert_dfa_accept(sequence_tests_2[1], sequence_tests_2[2][3][0], sequence_tests_2[2][3][1], sequence_tests_2[2][3][2])
def test_optional_tests_2_nfa_0():
  """Optional tests - input 0"""
  assert_nfa_accept(optional_tests_2[1], optional_tests_2[2][0][0], optional_tests_2[2][0][1], optional_tests_2[2][0][2])
def test_optional_tests_2_dfa_0():
  """Optional tests - input 0"""
  assert_dfa_accept(optional_tests_2[1], optional_tests_2[2][0][0], optional_tests_2[2][0][1], optional_tests_2[2][0][2])
def test_optional_tests_2_nfa_1():
  """Optional tests - input 1"""
  assert_nfa_accept(optional_tests_2[1], optional_tests_2[2][1][0], optional_tests_2[2][1][1], optional_tests_2[2][1][2])
def test_optional_tests_2_dfa_1():
  """Optional tests - input 1"""
  assert_dfa_accept(optional_tests_2[1], optional_tests_2[2][1][0], optional_tests_2[2][1][1], optional_tests_2[2][1][2])
def test_optional_tests_2_nfa_2():
  """Optional tests - input 2"""
  assert_nfa_accept(optional_tests_2[1], optional_tests_2[2][2][0], optional_tests_2[2][2][1], optional_tests_2[2][2][2])
def test_optional_tests_2_dfa_2():
  """Optional tests - input 2"""
  assert_dfa_accept(optional_tests_2[1], optional_tests_2[2][2][0], optional_tests_2[2][2][1], optional_tests_2[2][2][2])
def test_c_identifier_tests_nfa_0():
  """Matching an indetifier - input 0"""
  assert_nfa_accept(c_identifier_tests[1], c_identifier_tests[2][0][0], c_identifier_tests[2][0][1], c_identifier_tests[2][0][2])
def test_c_identifier_tests_dfa_0():
  """Matching an indetifier - input 0"""
  assert_dfa_accept(c_identifier_tests[1], c_identifier_tests[2][0][0], c_identifier_tests[2][0][1], c_identifier_tests[2][0][2])
def test_c_identifier_tests_nfa_1():
  """Matching an indetifier - input 1"""
  assert_nfa_accept(c_identifier_tests[1], c_identifier_tests[2][1][0], c_identifier_tests[2][1][1], c_identifier_tests[2][1][2])
def test_c_identifier_tests_dfa_1():
  """Matching an indetifier - input 1"""
  assert_dfa_accept(c_identifier_tests[1], c_identifier_tests[2][1][0], c_identifier_tests[2][1][1], c_identifier_tests[2][1][2])
def test_c_identifier_tests_nfa_2():
  """Matching an indetifier - input 2"""
  assert_nfa_accept(c_identifier_tests[1], c_identifier_tests[2][2][0], c_identifier_tests[2][2][1], c_identifier_tests[2][2][2])
def test_c_identifier_tests_dfa_2():
  """Matching an indetifier - input 2"""
  assert_dfa_accept(c_identifier_tests[1], c_identifier_tests[2][2][0], c_identifier_tests[2][2][1], c_identifier_tests[2][2][2])
def test_c_identifier_tests_nfa_3():
  """Matching an indetifier - input 3"""
  assert_nfa_accept(c_identifier_tests[1], c_identifier_tests[2][3][0], c_identifier_tests[2][3][1], c_identifier_tests[2][3][2])
def test_c_identifier_tests_dfa_3():
  """Matching an indetifier - input 3"""
  assert_dfa_accept(c_identifier_tests[1], c_identifier_tests[2][3][0], c_identifier_tests[2][3][1], c_identifier_tests[2][3][2])
def test_predefined_alnum_tests_nfa_0():
  """Predefined character set 'alnum' - input 0"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][0][0], predefined_alnum_tests[2][0][1], predefined_alnum_tests[2][0][2])
def test_predefined_alnum_tests_dfa_0():
  """Predefined character set 'alnum' - input 0"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][0][0], predefined_alnum_tests[2][0][1], predefined_alnum_tests[2][0][2])
def test_predefined_alnum_tests_nfa_1():
  """Predefined character set 'alnum' - input 1"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][1][0], predefined_alnum_tests[2][1][1], predefined_alnum_tests[2][1][2])
def test_predefined_alnum_tests_dfa_1():
  """Predefined character set 'alnum' - input 1"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][1][0], predefined_alnum_tests[2][1][1], predefined_alnum_tests[2][1][2])
def test_predefined_alnum_tests_nfa_2():
  """Predefined character set 'alnum' - input 2"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][2][0], predefined_alnum_tests[2][2][1], predefined_alnum_tests[2][2][2])
def test_predefined_alnum_tests_dfa_2():
  """Predefined character set 'alnum' - input 2"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][2][0], predefined_alnum_tests[2][2][1], predefined_alnum_tests[2][2][2])
def test_predefined_alnum_tests_nfa_3():
  """Predefined character set 'alnum' - input 3"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][3][0], predefined_alnum_tests[2][3][1], predefined_alnum_tests[2][3][2])
def test_predefined_alnum_tests_dfa_3():
  """Predefined character set 'alnum' - input 3"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][3][0], predefined_alnum_tests[2][3][1], predefined_alnum_tests[2][3][2])
def test_predefined_alnum_tests_nfa_4():
  """Predefined character set 'alnum' - input 4"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][4][0], predefined_alnum_tests[2][4][1], predefined_alnum_tests[2][4][2])
def test_predefined_alnum_tests_dfa_4():
  """Predefined character set 'alnum' - input 4"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][4][0], predefined_alnum_tests[2][4][1], predefined_alnum_tests[2][4][2])
def test_predefined_alnum_tests_nfa_5():
  """Predefined character set 'alnum' - input 5"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][5][0], predefined_alnum_tests[2][5][1], predefined_alnum_tests[2][5][2])
def test_predefined_alnum_tests_dfa_5():
  """Predefined character set 'alnum' - input 5"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][5][0], predefined_alnum_tests[2][5][1], predefined_alnum_tests[2][5][2])
def test_predefined_alnum_tests_nfa_6():
  """Predefined character set 'alnum' - input 6"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][6][0], predefined_alnum_tests[2][6][1], predefined_alnum_tests[2][6][2])
def test_predefined_alnum_tests_dfa_6():
  """Predefined character set 'alnum' - input 6"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][6][0], predefined_alnum_tests[2][6][1], predefined_alnum_tests[2][6][2])
def test_predefined_alnum_tests_nfa_7():
  """Predefined character set 'alnum' - input 7"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][7][0], predefined_alnum_tests[2][7][1], predefined_alnum_tests[2][7][2])
def test_predefined_alnum_tests_dfa_7():
  """Predefined character set 'alnum' - input 7"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][7][0], predefined_alnum_tests[2][7][1], predefined_alnum_tests[2][7][2])
def test_predefined_alnum_tests_nfa_8():
  """Predefined character set 'alnum' - input 8"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][8][0], predefined_alnum_tests[2][8][1], predefined_alnum_tests[2][8][2])
def test_predefined_alnum_tests_dfa_8():
  """Predefined character set 'alnum' - input 8"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][8][0], predefined_alnum_tests[2][8][1], predefined_alnum_tests[2][8][2])
def test_predefined_alnum_tests_nfa_9():
  """Predefined character set 'alnum' - input 9"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][9][0], predefined_alnum_tests[2][9][1], predefined_alnum_tests[2][9][2])
def test_predefined_alnum_tests_dfa_9():
  """Predefined character set 'alnum' - input 9"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][9][0], predefined_alnum_tests[2][9][1], predefined_alnum_tests[2][9][2])
def test_predefined_alnum_tests_nfa_10():
  """Predefined character set 'alnum' - input 10"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][10][0], predefined_alnum_tests[2][10][1], predefined_alnum_tests[2][10][2])
def test_predefined_alnum_tests_dfa_10():
  """Predefined character set 'alnum' - input 10"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][10][0], predefined_alnum_tests[2][10][1], predefined_alnum_tests[2][10][2])
def test_predefined_alnum_tests_nfa_11():
  """Predefined character set 'alnum' - input 11"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][11][0], predefined_alnum_tests[2][11][1], predefined_alnum_tests[2][11][2])
def test_predefined_alnum_tests_dfa_11():
  """Predefined character set 'alnum' - input 11"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][11][0], predefined_alnum_tests[2][11][1], predefined_alnum_tests[2][11][2])
def test_predefined_alnum_tests_nfa_12():
  """Predefined character set 'alnum' - input 12"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][12][0], predefined_alnum_tests[2][12][1], predefined_alnum_tests[2][12][2])
def test_predefined_alnum_tests_dfa_12():
  """Predefined character set 'alnum' - input 12"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][12][0], predefined_alnum_tests[2][12][1], predefined_alnum_tests[2][12][2])
def test_predefined_alnum_tests_nfa_13():
  """Predefined character set 'alnum' - input 13"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][13][0], predefined_alnum_tests[2][13][1], predefined_alnum_tests[2][13][2])
def test_predefined_alnum_tests_dfa_13():
  """Predefined character set 'alnum' - input 13"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][13][0], predefined_alnum_tests[2][13][1], predefined_alnum_tests[2][13][2])
def test_predefined_alnum_tests_nfa_14():
  """Predefined character set 'alnum' - input 14"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][14][0], predefined_alnum_tests[2][14][1], predefined_alnum_tests[2][14][2])
def test_predefined_alnum_tests_dfa_14():
  """Predefined character set 'alnum' - input 14"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][14][0], predefined_alnum_tests[2][14][1], predefined_alnum_tests[2][14][2])
def test_predefined_alnum_tests_nfa_15():
  """Predefined character set 'alnum' - input 15"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][15][0], predefined_alnum_tests[2][15][1], predefined_alnum_tests[2][15][2])
def test_predefined_alnum_tests_dfa_15():
  """Predefined character set 'alnum' - input 15"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][15][0], predefined_alnum_tests[2][15][1], predefined_alnum_tests[2][15][2])
def test_predefined_alnum_tests_nfa_16():
  """Predefined character set 'alnum' - input 16"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][16][0], predefined_alnum_tests[2][16][1], predefined_alnum_tests[2][16][2])
def test_predefined_alnum_tests_dfa_16():
  """Predefined character set 'alnum' - input 16"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][16][0], predefined_alnum_tests[2][16][1], predefined_alnum_tests[2][16][2])
def test_predefined_alnum_tests_nfa_17():
  """Predefined character set 'alnum' - input 17"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][17][0], predefined_alnum_tests[2][17][1], predefined_alnum_tests[2][17][2])
def test_predefined_alnum_tests_dfa_17():
  """Predefined character set 'alnum' - input 17"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][17][0], predefined_alnum_tests[2][17][1], predefined_alnum_tests[2][17][2])
def test_predefined_alnum_tests_nfa_18():
  """Predefined character set 'alnum' - input 18"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][18][0], predefined_alnum_tests[2][18][1], predefined_alnum_tests[2][18][2])
def test_predefined_alnum_tests_dfa_18():
  """Predefined character set 'alnum' - input 18"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][18][0], predefined_alnum_tests[2][18][1], predefined_alnum_tests[2][18][2])
def test_predefined_alnum_tests_nfa_19():
  """Predefined character set 'alnum' - input 19"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][19][0], predefined_alnum_tests[2][19][1], predefined_alnum_tests[2][19][2])
def test_predefined_alnum_tests_dfa_19():
  """Predefined character set 'alnum' - input 19"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][19][0], predefined_alnum_tests[2][19][1], predefined_alnum_tests[2][19][2])
def test_predefined_alnum_tests_nfa_20():
  """Predefined character set 'alnum' - input 20"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][20][0], predefined_alnum_tests[2][20][1], predefined_alnum_tests[2][20][2])
def test_predefined_alnum_tests_dfa_20():
  """Predefined character set 'alnum' - input 20"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][20][0], predefined_alnum_tests[2][20][1], predefined_alnum_tests[2][20][2])
def test_predefined_alnum_tests_nfa_21():
  """Predefined character set 'alnum' - input 21"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][21][0], predefined_alnum_tests[2][21][1], predefined_alnum_tests[2][21][2])
def test_predefined_alnum_tests_dfa_21():
  """Predefined character set 'alnum' - input 21"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][21][0], predefined_alnum_tests[2][21][1], predefined_alnum_tests[2][21][2])
def test_predefined_alnum_tests_nfa_22():
  """Predefined character set 'alnum' - input 22"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][22][0], predefined_alnum_tests[2][22][1], predefined_alnum_tests[2][22][2])
def test_predefined_alnum_tests_dfa_22():
  """Predefined character set 'alnum' - input 22"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][22][0], predefined_alnum_tests[2][22][1], predefined_alnum_tests[2][22][2])
def test_predefined_alnum_tests_nfa_23():
  """Predefined character set 'alnum' - input 23"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][23][0], predefined_alnum_tests[2][23][1], predefined_alnum_tests[2][23][2])
def test_predefined_alnum_tests_dfa_23():
  """Predefined character set 'alnum' - input 23"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][23][0], predefined_alnum_tests[2][23][1], predefined_alnum_tests[2][23][2])
def test_predefined_alnum_tests_nfa_24():
  """Predefined character set 'alnum' - input 24"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][24][0], predefined_alnum_tests[2][24][1], predefined_alnum_tests[2][24][2])
def test_predefined_alnum_tests_dfa_24():
  """Predefined character set 'alnum' - input 24"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][24][0], predefined_alnum_tests[2][24][1], predefined_alnum_tests[2][24][2])
def test_predefined_alnum_tests_nfa_25():
  """Predefined character set 'alnum' - input 25"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][25][0], predefined_alnum_tests[2][25][1], predefined_alnum_tests[2][25][2])
def test_predefined_alnum_tests_dfa_25():
  """Predefined character set 'alnum' - input 25"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][25][0], predefined_alnum_tests[2][25][1], predefined_alnum_tests[2][25][2])
def test_predefined_alnum_tests_nfa_26():
  """Predefined character set 'alnum' - input 26"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][26][0], predefined_alnum_tests[2][26][1], predefined_alnum_tests[2][26][2])
def test_predefined_alnum_tests_dfa_26():
  """Predefined character set 'alnum' - input 26"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][26][0], predefined_alnum_tests[2][26][1], predefined_alnum_tests[2][26][2])
def test_predefined_alnum_tests_nfa_27():
  """Predefined character set 'alnum' - input 27"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][27][0], predefined_alnum_tests[2][27][1], predefined_alnum_tests[2][27][2])
def test_predefined_alnum_tests_dfa_27():
  """Predefined character set 'alnum' - input 27"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][27][0], predefined_alnum_tests[2][27][1], predefined_alnum_tests[2][27][2])
def test_predefined_alnum_tests_nfa_28():
  """Predefined character set 'alnum' - input 28"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][28][0], predefined_alnum_tests[2][28][1], predefined_alnum_tests[2][28][2])
def test_predefined_alnum_tests_dfa_28():
  """Predefined character set 'alnum' - input 28"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][28][0], predefined_alnum_tests[2][28][1], predefined_alnum_tests[2][28][2])
def test_predefined_alnum_tests_nfa_29():
  """Predefined character set 'alnum' - input 29"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][29][0], predefined_alnum_tests[2][29][1], predefined_alnum_tests[2][29][2])
def test_predefined_alnum_tests_dfa_29():
  """Predefined character set 'alnum' - input 29"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][29][0], predefined_alnum_tests[2][29][1], predefined_alnum_tests[2][29][2])
def test_predefined_alnum_tests_nfa_30():
  """Predefined character set 'alnum' - input 30"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][30][0], predefined_alnum_tests[2][30][1], predefined_alnum_tests[2][30][2])
def test_predefined_alnum_tests_dfa_30():
  """Predefined character set 'alnum' - input 30"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][30][0], predefined_alnum_tests[2][30][1], predefined_alnum_tests[2][30][2])
def test_predefined_alnum_tests_nfa_31():
  """Predefined character set 'alnum' - input 31"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][31][0], predefined_alnum_tests[2][31][1], predefined_alnum_tests[2][31][2])
def test_predefined_alnum_tests_dfa_31():
  """Predefined character set 'alnum' - input 31"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][31][0], predefined_alnum_tests[2][31][1], predefined_alnum_tests[2][31][2])
def test_predefined_alnum_tests_nfa_32():
  """Predefined character set 'alnum' - input 32"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][32][0], predefined_alnum_tests[2][32][1], predefined_alnum_tests[2][32][2])
def test_predefined_alnum_tests_dfa_32():
  """Predefined character set 'alnum' - input 32"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][32][0], predefined_alnum_tests[2][32][1], predefined_alnum_tests[2][32][2])
def test_predefined_alnum_tests_nfa_33():
  """Predefined character set 'alnum' - input 33"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][33][0], predefined_alnum_tests[2][33][1], predefined_alnum_tests[2][33][2])
def test_predefined_alnum_tests_dfa_33():
  """Predefined character set 'alnum' - input 33"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][33][0], predefined_alnum_tests[2][33][1], predefined_alnum_tests[2][33][2])
def test_predefined_alnum_tests_nfa_34():
  """Predefined character set 'alnum' - input 34"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][34][0], predefined_alnum_tests[2][34][1], predefined_alnum_tests[2][34][2])
def test_predefined_alnum_tests_dfa_34():
  """Predefined character set 'alnum' - input 34"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][34][0], predefined_alnum_tests[2][34][1], predefined_alnum_tests[2][34][2])
def test_predefined_alnum_tests_nfa_35():
  """Predefined character set 'alnum' - input 35"""
  assert_nfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][35][0], predefined_alnum_tests[2][35][1], predefined_alnum_tests[2][35][2])
def test_predefined_alnum_tests_dfa_35():
  """Predefined character set 'alnum' - input 35"""
  assert_dfa_accept(predefined_alnum_tests[1], predefined_alnum_tests[2][35][0], predefined_alnum_tests[2][35][1], predefined_alnum_tests[2][35][2])
def test_c_keywords_and_identifier_tests_nfa_0():
  """C language keywords and idenfier - input 0"""
  assert_nfa_accept(c_keywords_and_identifier_tests[1], c_keywords_and_identifier_tests[2][0][0], c_keywords_and_identifier_tests[2][0][1], c_keywords_and_identifier_tests[2][0][2])
def test_c_keywords_and_identifier_tests_dfa_0():
  """C language keywords and idenfier - input 0"""
  assert_dfa_accept(c_keywords_and_identifier_tests[1], c_keywords_and_identifier_tests[2][0][0], c_keywords_and_identifier_tests[2][0][1], c_keywords_and_identifier_tests[2][0][2])
def test_c_keywords_and_identifier_tests_nfa_1():
  """C language keywords and idenfier - input 1"""
  assert_nfa_accept(c_keywords_and_identifier_tests[1], c_keywords_and_identifier_tests[2][1][0], c_keywords_and_identifier_tests[2][1][1], c_keywords_and_identifier_tests[2][1][2])
def test_c_keywords_and_identifier_tests_dfa_1():
  """C language keywords and idenfier - input 1"""
  assert_dfa_accept(c_keywords_and_identifier_tests[1], c_keywords_and_identifier_tests[2][1][0], c_keywords_and_identifier_tests[2][1][1], c_keywords_and_identifier_tests[2][1][2])
def test_c_keywords_and_identifier_tests_nfa_2():
  """C language keywords and idenfier - input 2"""
  assert_nfa_accept(c_keywords_and_identifier_tests[1], c_keywords_and_identifier_tests[2][2][0], c_keywords_and_identifier_tests[2][2][1], c_keywords_and_identifier_tests[2][2][2])
def test_c_keywords_and_identifier_tests_dfa_2():
  """C language keywords and idenfier - input 2"""
  assert_dfa_accept(c_keywords_and_identifier_tests[1], c_keywords_and_identifier_tests[2][2][0], c_keywords_and_identifier_tests[2][2][1], c_keywords_and_identifier_tests[2][2][2])
def test_integer_const_tests_nfa_0():
  """Integer constant tests - input 0"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][0][0], integer_const_tests[2][0][1], integer_const_tests[2][0][2])
def test_integer_const_tests_dfa_0():
  """Integer constant tests - input 0"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][0][0], integer_const_tests[2][0][1], integer_const_tests[2][0][2])
def test_integer_const_tests_nfa_1():
  """Integer constant tests - input 1"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][1][0], integer_const_tests[2][1][1], integer_const_tests[2][1][2])
def test_integer_const_tests_dfa_1():
  """Integer constant tests - input 1"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][1][0], integer_const_tests[2][1][1], integer_const_tests[2][1][2])
def test_integer_const_tests_nfa_2():
  """Integer constant tests - input 2"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][2][0], integer_const_tests[2][2][1], integer_const_tests[2][2][2])
def test_integer_const_tests_dfa_2():
  """Integer constant tests - input 2"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][2][0], integer_const_tests[2][2][1], integer_const_tests[2][2][2])
def test_integer_const_tests_nfa_3():
  """Integer constant tests - input 3"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][3][0], integer_const_tests[2][3][1], integer_const_tests[2][3][2])
def test_integer_const_tests_dfa_3():
  """Integer constant tests - input 3"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][3][0], integer_const_tests[2][3][1], integer_const_tests[2][3][2])
def test_integer_const_tests_nfa_4():
  """Integer constant tests - input 4"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][4][0], integer_const_tests[2][4][1], integer_const_tests[2][4][2])
def test_integer_const_tests_dfa_4():
  """Integer constant tests - input 4"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][4][0], integer_const_tests[2][4][1], integer_const_tests[2][4][2])
def test_integer_const_tests_nfa_5():
  """Integer constant tests - input 5"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][5][0], integer_const_tests[2][5][1], integer_const_tests[2][5][2])
def test_integer_const_tests_dfa_5():
  """Integer constant tests - input 5"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][5][0], integer_const_tests[2][5][1], integer_const_tests[2][5][2])
def test_integer_const_tests_nfa_6():
  """Integer constant tests - input 6"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][6][0], integer_const_tests[2][6][1], integer_const_tests[2][6][2])
def test_integer_const_tests_dfa_6():
  """Integer constant tests - input 6"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][6][0], integer_const_tests[2][6][1], integer_const_tests[2][6][2])
def test_integer_const_tests_nfa_7():
  """Integer constant tests - input 7"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][7][0], integer_const_tests[2][7][1], integer_const_tests[2][7][2])
def test_integer_const_tests_dfa_7():
  """Integer constant tests - input 7"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][7][0], integer_const_tests[2][7][1], integer_const_tests[2][7][2])
def test_integer_const_tests_nfa_8():
  """Integer constant tests - input 8"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][8][0], integer_const_tests[2][8][1], integer_const_tests[2][8][2])
def test_integer_const_tests_dfa_8():
  """Integer constant tests - input 8"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][8][0], integer_const_tests[2][8][1], integer_const_tests[2][8][2])
def test_integer_const_tests_nfa_9():
  """Integer constant tests - input 9"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][9][0], integer_const_tests[2][9][1], integer_const_tests[2][9][2])
def test_integer_const_tests_dfa_9():
  """Integer constant tests - input 9"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][9][0], integer_const_tests[2][9][1], integer_const_tests[2][9][2])
def test_integer_const_tests_nfa_10():
  """Integer constant tests - input 10"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][10][0], integer_const_tests[2][10][1], integer_const_tests[2][10][2])
def test_integer_const_tests_dfa_10():
  """Integer constant tests - input 10"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][10][0], integer_const_tests[2][10][1], integer_const_tests[2][10][2])
def test_integer_const_tests_nfa_11():
  """Integer constant tests - input 11"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][11][0], integer_const_tests[2][11][1], integer_const_tests[2][11][2])
def test_integer_const_tests_dfa_11():
  """Integer constant tests - input 11"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][11][0], integer_const_tests[2][11][1], integer_const_tests[2][11][2])
def test_integer_const_tests_nfa_12():
  """Integer constant tests - input 12"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][12][0], integer_const_tests[2][12][1], integer_const_tests[2][12][2])
def test_integer_const_tests_dfa_12():
  """Integer constant tests - input 12"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][12][0], integer_const_tests[2][12][1], integer_const_tests[2][12][2])
def test_integer_const_tests_nfa_13():
  """Integer constant tests - input 13"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][13][0], integer_const_tests[2][13][1], integer_const_tests[2][13][2])
def test_integer_const_tests_dfa_13():
  """Integer constant tests - input 13"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][13][0], integer_const_tests[2][13][1], integer_const_tests[2][13][2])
def test_integer_const_tests_nfa_14():
  """Integer constant tests - input 14"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][14][0], integer_const_tests[2][14][1], integer_const_tests[2][14][2])
def test_integer_const_tests_dfa_14():
  """Integer constant tests - input 14"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][14][0], integer_const_tests[2][14][1], integer_const_tests[2][14][2])
def test_integer_const_tests_nfa_15():
  """Integer constant tests - input 15"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][15][0], integer_const_tests[2][15][1], integer_const_tests[2][15][2])
def test_integer_const_tests_dfa_15():
  """Integer constant tests - input 15"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][15][0], integer_const_tests[2][15][1], integer_const_tests[2][15][2])
def test_integer_const_tests_nfa_16():
  """Integer constant tests - input 16"""
  assert_nfa_accept(integer_const_tests[1], integer_const_tests[2][16][0], integer_const_tests[2][16][1], integer_const_tests[2][16][2])
def test_integer_const_tests_dfa_16():
  """Integer constant tests - input 16"""
  assert_dfa_accept(integer_const_tests[1], integer_const_tests[2][16][0], integer_const_tests[2][16][1], integer_const_tests[2][16][2])
def test_float_or_integer_const_tests_nfa_0():
  """Float or Integer constant tests - input 0"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][0][0], float_or_integer_const_tests[2][0][1], float_or_integer_const_tests[2][0][2])
def test_float_or_integer_const_tests_dfa_0():
  """Float or Integer constant tests - input 0"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][0][0], float_or_integer_const_tests[2][0][1], float_or_integer_const_tests[2][0][2])
def test_float_or_integer_const_tests_nfa_1():
  """Float or Integer constant tests - input 1"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][1][0], float_or_integer_const_tests[2][1][1], float_or_integer_const_tests[2][1][2])
def test_float_or_integer_const_tests_dfa_1():
  """Float or Integer constant tests - input 1"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][1][0], float_or_integer_const_tests[2][1][1], float_or_integer_const_tests[2][1][2])
def test_float_or_integer_const_tests_nfa_2():
  """Float or Integer constant tests - input 2"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][2][0], float_or_integer_const_tests[2][2][1], float_or_integer_const_tests[2][2][2])
def test_float_or_integer_const_tests_dfa_2():
  """Float or Integer constant tests - input 2"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][2][0], float_or_integer_const_tests[2][2][1], float_or_integer_const_tests[2][2][2])
def test_float_or_integer_const_tests_nfa_3():
  """Float or Integer constant tests - input 3"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][3][0], float_or_integer_const_tests[2][3][1], float_or_integer_const_tests[2][3][2])
def test_float_or_integer_const_tests_dfa_3():
  """Float or Integer constant tests - input 3"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][3][0], float_or_integer_const_tests[2][3][1], float_or_integer_const_tests[2][3][2])
def test_float_or_integer_const_tests_nfa_4():
  """Float or Integer constant tests - input 4"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][4][0], float_or_integer_const_tests[2][4][1], float_or_integer_const_tests[2][4][2])
def test_float_or_integer_const_tests_dfa_4():
  """Float or Integer constant tests - input 4"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][4][0], float_or_integer_const_tests[2][4][1], float_or_integer_const_tests[2][4][2])
def test_float_or_integer_const_tests_nfa_5():
  """Float or Integer constant tests - input 5"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][5][0], float_or_integer_const_tests[2][5][1], float_or_integer_const_tests[2][5][2])
def test_float_or_integer_const_tests_dfa_5():
  """Float or Integer constant tests - input 5"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][5][0], float_or_integer_const_tests[2][5][1], float_or_integer_const_tests[2][5][2])
def test_float_or_integer_const_tests_nfa_6():
  """Float or Integer constant tests - input 6"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][6][0], float_or_integer_const_tests[2][6][1], float_or_integer_const_tests[2][6][2])
def test_float_or_integer_const_tests_dfa_6():
  """Float or Integer constant tests - input 6"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][6][0], float_or_integer_const_tests[2][6][1], float_or_integer_const_tests[2][6][2])
def test_float_or_integer_const_tests_nfa_7():
  """Float or Integer constant tests - input 7"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][7][0], float_or_integer_const_tests[2][7][1], float_or_integer_const_tests[2][7][2])
def test_float_or_integer_const_tests_dfa_7():
  """Float or Integer constant tests - input 7"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][7][0], float_or_integer_const_tests[2][7][1], float_or_integer_const_tests[2][7][2])
def test_float_or_integer_const_tests_nfa_8():
  """Float or Integer constant tests - input 8"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][8][0], float_or_integer_const_tests[2][8][1], float_or_integer_const_tests[2][8][2])
def test_float_or_integer_const_tests_dfa_8():
  """Float or Integer constant tests - input 8"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][8][0], float_or_integer_const_tests[2][8][1], float_or_integer_const_tests[2][8][2])
def test_float_or_integer_const_tests_nfa_9():
  """Float or Integer constant tests - input 9"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][9][0], float_or_integer_const_tests[2][9][1], float_or_integer_const_tests[2][9][2])
def test_float_or_integer_const_tests_dfa_9():
  """Float or Integer constant tests - input 9"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][9][0], float_or_integer_const_tests[2][9][1], float_or_integer_const_tests[2][9][2])
def test_float_or_integer_const_tests_nfa_10():
  """Float or Integer constant tests - input 10"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][10][0], float_or_integer_const_tests[2][10][1], float_or_integer_const_tests[2][10][2])
def test_float_or_integer_const_tests_dfa_10():
  """Float or Integer constant tests - input 10"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][10][0], float_or_integer_const_tests[2][10][1], float_or_integer_const_tests[2][10][2])
def test_float_or_integer_const_tests_nfa_11():
  """Float or Integer constant tests - input 11"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][11][0], float_or_integer_const_tests[2][11][1], float_or_integer_const_tests[2][11][2])
def test_float_or_integer_const_tests_dfa_11():
  """Float or Integer constant tests - input 11"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][11][0], float_or_integer_const_tests[2][11][1], float_or_integer_const_tests[2][11][2])
def test_float_or_integer_const_tests_nfa_12():
  """Float or Integer constant tests - input 12"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][12][0], float_or_integer_const_tests[2][12][1], float_or_integer_const_tests[2][12][2])
def test_float_or_integer_const_tests_dfa_12():
  """Float or Integer constant tests - input 12"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][12][0], float_or_integer_const_tests[2][12][1], float_or_integer_const_tests[2][12][2])
def test_float_or_integer_const_tests_nfa_13():
  """Float or Integer constant tests - input 13"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][13][0], float_or_integer_const_tests[2][13][1], float_or_integer_const_tests[2][13][2])
def test_float_or_integer_const_tests_dfa_13():
  """Float or Integer constant tests - input 13"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][13][0], float_or_integer_const_tests[2][13][1], float_or_integer_const_tests[2][13][2])
def test_float_or_integer_const_tests_nfa_14():
  """Float or Integer constant tests - input 14"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][14][0], float_or_integer_const_tests[2][14][1], float_or_integer_const_tests[2][14][2])
def test_float_or_integer_const_tests_dfa_14():
  """Float or Integer constant tests - input 14"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][14][0], float_or_integer_const_tests[2][14][1], float_or_integer_const_tests[2][14][2])
def test_float_or_integer_const_tests_nfa_15():
  """Float or Integer constant tests - input 15"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][15][0], float_or_integer_const_tests[2][15][1], float_or_integer_const_tests[2][15][2])
def test_float_or_integer_const_tests_dfa_15():
  """Float or Integer constant tests - input 15"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][15][0], float_or_integer_const_tests[2][15][1], float_or_integer_const_tests[2][15][2])
def test_float_or_integer_const_tests_nfa_16():
  """Float or Integer constant tests - input 16"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][16][0], float_or_integer_const_tests[2][16][1], float_or_integer_const_tests[2][16][2])
def test_float_or_integer_const_tests_dfa_16():
  """Float or Integer constant tests - input 16"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][16][0], float_or_integer_const_tests[2][16][1], float_or_integer_const_tests[2][16][2])
def test_float_or_integer_const_tests_nfa_17():
  """Float or Integer constant tests - input 17"""
  assert_nfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][17][0], float_or_integer_const_tests[2][17][1], float_or_integer_const_tests[2][17][2])
def test_float_or_integer_const_tests_dfa_17():
  """Float or Integer constant tests - input 17"""
  assert_dfa_accept(float_or_integer_const_tests[1], float_or_integer_const_tests[2][17][0], float_or_integer_const_tests[2][17][1], float_or_integer_const_tests[2][17][2])
def test_dot_tests_nfa_0():
  """dot - input 0"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][0][0], dot_tests[2][0][1], dot_tests[2][0][2])
def test_dot_tests_dfa_0():
  """dot - input 0"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][0][0], dot_tests[2][0][1], dot_tests[2][0][2])
def test_dot_tests_nfa_1():
  """dot - input 1"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][1][0], dot_tests[2][1][1], dot_tests[2][1][2])
def test_dot_tests_dfa_1():
  """dot - input 1"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][1][0], dot_tests[2][1][1], dot_tests[2][1][2])
def test_dot_tests_nfa_2():
  """dot - input 2"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][2][0], dot_tests[2][2][1], dot_tests[2][2][2])
def test_dot_tests_dfa_2():
  """dot - input 2"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][2][0], dot_tests[2][2][1], dot_tests[2][2][2])
def test_dot_tests_nfa_3():
  """dot - input 3"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][3][0], dot_tests[2][3][1], dot_tests[2][3][2])
def test_dot_tests_dfa_3():
  """dot - input 3"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][3][0], dot_tests[2][3][1], dot_tests[2][3][2])
def test_dot_tests_nfa_4():
  """dot - input 4"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][4][0], dot_tests[2][4][1], dot_tests[2][4][2])
def test_dot_tests_dfa_4():
  """dot - input 4"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][4][0], dot_tests[2][4][1], dot_tests[2][4][2])
def test_dot_tests_nfa_5():
  """dot - input 5"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][5][0], dot_tests[2][5][1], dot_tests[2][5][2])
def test_dot_tests_dfa_5():
  """dot - input 5"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][5][0], dot_tests[2][5][1], dot_tests[2][5][2])
def test_dot_tests_nfa_6():
  """dot - input 6"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][6][0], dot_tests[2][6][1], dot_tests[2][6][2])
def test_dot_tests_dfa_6():
  """dot - input 6"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][6][0], dot_tests[2][6][1], dot_tests[2][6][2])
def test_dot_tests_nfa_7():
  """dot - input 7"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][7][0], dot_tests[2][7][1], dot_tests[2][7][2])
def test_dot_tests_dfa_7():
  """dot - input 7"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][7][0], dot_tests[2][7][1], dot_tests[2][7][2])
def test_dot_tests_nfa_8():
  """dot - input 8"""
  assert_nfa_accept(dot_tests[1], dot_tests[2][8][0], dot_tests[2][8][1], dot_tests[2][8][2])
def test_dot_tests_dfa_8():
  """dot - input 8"""
  assert_dfa_accept(dot_tests[1], dot_tests[2][8][0], dot_tests[2][8][1], dot_tests[2][8][2])
def test_dot_tests_2_nfa_0():
  """dot 2 - input 0"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][0][0], dot_tests_2[2][0][1], dot_tests_2[2][0][2])
def test_dot_tests_2_dfa_0():
  """dot 2 - input 0"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][0][0], dot_tests_2[2][0][1], dot_tests_2[2][0][2])
def test_dot_tests_2_nfa_1():
  """dot 2 - input 1"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][1][0], dot_tests_2[2][1][1], dot_tests_2[2][1][2])
def test_dot_tests_2_dfa_1():
  """dot 2 - input 1"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][1][0], dot_tests_2[2][1][1], dot_tests_2[2][1][2])
def test_dot_tests_2_nfa_2():
  """dot 2 - input 2"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][2][0], dot_tests_2[2][2][1], dot_tests_2[2][2][2])
def test_dot_tests_2_dfa_2():
  """dot 2 - input 2"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][2][0], dot_tests_2[2][2][1], dot_tests_2[2][2][2])
def test_dot_tests_2_nfa_3():
  """dot 2 - input 3"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][3][0], dot_tests_2[2][3][1], dot_tests_2[2][3][2])
def test_dot_tests_2_dfa_3():
  """dot 2 - input 3"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][3][0], dot_tests_2[2][3][1], dot_tests_2[2][3][2])
def test_dot_tests_2_nfa_4():
  """dot 2 - input 4"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][4][0], dot_tests_2[2][4][1], dot_tests_2[2][4][2])
def test_dot_tests_2_dfa_4():
  """dot 2 - input 4"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][4][0], dot_tests_2[2][4][1], dot_tests_2[2][4][2])
def test_dot_tests_2_nfa_5():
  """dot 2 - input 5"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][5][0], dot_tests_2[2][5][1], dot_tests_2[2][5][2])
def test_dot_tests_2_dfa_5():
  """dot 2 - input 5"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][5][0], dot_tests_2[2][5][1], dot_tests_2[2][5][2])
def test_dot_tests_2_nfa_6():
  """dot 2 - input 6"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][6][0], dot_tests_2[2][6][1], dot_tests_2[2][6][2])
def test_dot_tests_2_dfa_6():
  """dot 2 - input 6"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][6][0], dot_tests_2[2][6][1], dot_tests_2[2][6][2])
def test_dot_tests_2_nfa_7():
  """dot 2 - input 7"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][7][0], dot_tests_2[2][7][1], dot_tests_2[2][7][2])
def test_dot_tests_2_dfa_7():
  """dot 2 - input 7"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][7][0], dot_tests_2[2][7][1], dot_tests_2[2][7][2])
def test_dot_tests_2_nfa_8():
  """dot 2 - input 8"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][8][0], dot_tests_2[2][8][1], dot_tests_2[2][8][2])
def test_dot_tests_2_dfa_8():
  """dot 2 - input 8"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][8][0], dot_tests_2[2][8][1], dot_tests_2[2][8][2])
def test_dot_tests_2_nfa_9():
  """dot 2 - input 9"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][9][0], dot_tests_2[2][9][1], dot_tests_2[2][9][2])
def test_dot_tests_2_dfa_9():
  """dot 2 - input 9"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][9][0], dot_tests_2[2][9][1], dot_tests_2[2][9][2])
def test_dot_tests_2_nfa_10():
  """dot 2 - input 10"""
  assert_nfa_accept(dot_tests_2[1], dot_tests_2[2][10][0], dot_tests_2[2][10][1], dot_tests_2[2][10][2])
def test_dot_tests_2_dfa_10():
  """dot 2 - input 10"""
  assert_dfa_accept(dot_tests_2[1], dot_tests_2[2][10][0], dot_tests_2[2][10][1], dot_tests_2[2][10][2])
def test_exclude_char_tests_nfa_0():
  """exclude char set - input 0"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][0][0], exclude_char_tests[2][0][1], exclude_char_tests[2][0][2])
def test_exclude_char_tests_dfa_0():
  """exclude char set - input 0"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][0][0], exclude_char_tests[2][0][1], exclude_char_tests[2][0][2])
def test_exclude_char_tests_nfa_1():
  """exclude char set - input 1"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][1][0], exclude_char_tests[2][1][1], exclude_char_tests[2][1][2])
def test_exclude_char_tests_dfa_1():
  """exclude char set - input 1"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][1][0], exclude_char_tests[2][1][1], exclude_char_tests[2][1][2])
def test_exclude_char_tests_nfa_2():
  """exclude char set - input 2"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][2][0], exclude_char_tests[2][2][1], exclude_char_tests[2][2][2])
def test_exclude_char_tests_dfa_2():
  """exclude char set - input 2"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][2][0], exclude_char_tests[2][2][1], exclude_char_tests[2][2][2])
def test_exclude_char_tests_nfa_3():
  """exclude char set - input 3"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][3][0], exclude_char_tests[2][3][1], exclude_char_tests[2][3][2])
def test_exclude_char_tests_dfa_3():
  """exclude char set - input 3"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][3][0], exclude_char_tests[2][3][1], exclude_char_tests[2][3][2])
def test_exclude_char_tests_nfa_4():
  """exclude char set - input 4"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][4][0], exclude_char_tests[2][4][1], exclude_char_tests[2][4][2])
def test_exclude_char_tests_dfa_4():
  """exclude char set - input 4"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][4][0], exclude_char_tests[2][4][1], exclude_char_tests[2][4][2])
def test_exclude_char_tests_nfa_5():
  """exclude char set - input 5"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][5][0], exclude_char_tests[2][5][1], exclude_char_tests[2][5][2])
def test_exclude_char_tests_dfa_5():
  """exclude char set - input 5"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][5][0], exclude_char_tests[2][5][1], exclude_char_tests[2][5][2])
def test_exclude_char_tests_nfa_6():
  """exclude char set - input 6"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][6][0], exclude_char_tests[2][6][1], exclude_char_tests[2][6][2])
def test_exclude_char_tests_dfa_6():
  """exclude char set - input 6"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][6][0], exclude_char_tests[2][6][1], exclude_char_tests[2][6][2])
def test_exclude_char_tests_nfa_7():
  """exclude char set - input 7"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][7][0], exclude_char_tests[2][7][1], exclude_char_tests[2][7][2])
def test_exclude_char_tests_dfa_7():
  """exclude char set - input 7"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][7][0], exclude_char_tests[2][7][1], exclude_char_tests[2][7][2])
def test_exclude_char_tests_nfa_8():
  """exclude char set - input 8"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][8][0], exclude_char_tests[2][8][1], exclude_char_tests[2][8][2])
def test_exclude_char_tests_dfa_8():
  """exclude char set - input 8"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][8][0], exclude_char_tests[2][8][1], exclude_char_tests[2][8][2])
def test_exclude_char_tests_nfa_9():
  """exclude char set - input 9"""
  assert_nfa_accept(exclude_char_tests[1], exclude_char_tests[2][9][0], exclude_char_tests[2][9][1], exclude_char_tests[2][9][2])
def test_exclude_char_tests_dfa_9():
  """exclude char set - input 9"""
  assert_dfa_accept(exclude_char_tests[1], exclude_char_tests[2][9][0], exclude_char_tests[2][9][1], exclude_char_tests[2][9][2])
def test_exclude_char_tests_2_nfa_0():
  """exclude char set - input 0"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][0][0], exclude_char_tests_2[2][0][1], exclude_char_tests_2[2][0][2])
def test_exclude_char_tests_2_dfa_0():
  """exclude char set - input 0"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][0][0], exclude_char_tests_2[2][0][1], exclude_char_tests_2[2][0][2])
def test_exclude_char_tests_2_nfa_1():
  """exclude char set - input 1"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][1][0], exclude_char_tests_2[2][1][1], exclude_char_tests_2[2][1][2])
def test_exclude_char_tests_2_dfa_1():
  """exclude char set - input 1"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][1][0], exclude_char_tests_2[2][1][1], exclude_char_tests_2[2][1][2])
def test_exclude_char_tests_2_nfa_2():
  """exclude char set - input 2"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][2][0], exclude_char_tests_2[2][2][1], exclude_char_tests_2[2][2][2])
def test_exclude_char_tests_2_dfa_2():
  """exclude char set - input 2"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][2][0], exclude_char_tests_2[2][2][1], exclude_char_tests_2[2][2][2])
def test_exclude_char_tests_2_nfa_3():
  """exclude char set - input 3"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][3][0], exclude_char_tests_2[2][3][1], exclude_char_tests_2[2][3][2])
def test_exclude_char_tests_2_dfa_3():
  """exclude char set - input 3"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][3][0], exclude_char_tests_2[2][3][1], exclude_char_tests_2[2][3][2])
def test_exclude_char_tests_2_nfa_4():
  """exclude char set - input 4"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][4][0], exclude_char_tests_2[2][4][1], exclude_char_tests_2[2][4][2])
def test_exclude_char_tests_2_dfa_4():
  """exclude char set - input 4"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][4][0], exclude_char_tests_2[2][4][1], exclude_char_tests_2[2][4][2])
def test_exclude_char_tests_2_nfa_5():
  """exclude char set - input 5"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][5][0], exclude_char_tests_2[2][5][1], exclude_char_tests_2[2][5][2])
def test_exclude_char_tests_2_dfa_5():
  """exclude char set - input 5"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][5][0], exclude_char_tests_2[2][5][1], exclude_char_tests_2[2][5][2])
def test_exclude_char_tests_2_nfa_6():
  """exclude char set - input 6"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][6][0], exclude_char_tests_2[2][6][1], exclude_char_tests_2[2][6][2])
def test_exclude_char_tests_2_dfa_6():
  """exclude char set - input 6"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][6][0], exclude_char_tests_2[2][6][1], exclude_char_tests_2[2][6][2])
def test_exclude_char_tests_2_nfa_7():
  """exclude char set - input 7"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][7][0], exclude_char_tests_2[2][7][1], exclude_char_tests_2[2][7][2])
def test_exclude_char_tests_2_dfa_7():
  """exclude char set - input 7"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][7][0], exclude_char_tests_2[2][7][1], exclude_char_tests_2[2][7][2])
def test_exclude_char_tests_2_nfa_8():
  """exclude char set - input 8"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][8][0], exclude_char_tests_2[2][8][1], exclude_char_tests_2[2][8][2])
def test_exclude_char_tests_2_dfa_8():
  """exclude char set - input 8"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][8][0], exclude_char_tests_2[2][8][1], exclude_char_tests_2[2][8][2])
def test_exclude_char_tests_2_nfa_9():
  """exclude char set - input 9"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][9][0], exclude_char_tests_2[2][9][1], exclude_char_tests_2[2][9][2])
def test_exclude_char_tests_2_dfa_9():
  """exclude char set - input 9"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][9][0], exclude_char_tests_2[2][9][1], exclude_char_tests_2[2][9][2])
def test_exclude_char_tests_2_nfa_10():
  """exclude char set - input 10"""
  assert_nfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][10][0], exclude_char_tests_2[2][10][1], exclude_char_tests_2[2][10][2])
def test_exclude_char_tests_2_dfa_10():
  """exclude char set - input 10"""
  assert_dfa_accept(exclude_char_tests_2[1], exclude_char_tests_2[2][10][0], exclude_char_tests_2[2][10][1], exclude_char_tests_2[2][10][2])
def test_quoted_string_tests_nfa_0():
  """Quoted string stes - input 0"""
  assert_nfa_accept(quoted_string_tests[1], quoted_string_tests[2][0][0], quoted_string_tests[2][0][1], quoted_string_tests[2][0][2])
def test_quoted_string_tests_dfa_0():
  """Quoted string stes - input 0"""
  assert_dfa_accept(quoted_string_tests[1], quoted_string_tests[2][0][0], quoted_string_tests[2][0][1], quoted_string_tests[2][0][2])
def test_quoted_string_tests_nfa_1():
  """Quoted string stes - input 1"""
  assert_nfa_accept(quoted_string_tests[1], quoted_string_tests[2][1][0], quoted_string_tests[2][1][1], quoted_string_tests[2][1][2])
def test_quoted_string_tests_dfa_1():
  """Quoted string stes - input 1"""
  assert_dfa_accept(quoted_string_tests[1], quoted_string_tests[2][1][0], quoted_string_tests[2][1][1], quoted_string_tests[2][1][2])
def test_quoted_string_tests_nfa_2():
  """Quoted string stes - input 2"""
  assert_nfa_accept(quoted_string_tests[1], quoted_string_tests[2][2][0], quoted_string_tests[2][2][1], quoted_string_tests[2][2][2])
def test_quoted_string_tests_dfa_2():
  """Quoted string stes - input 2"""
  assert_dfa_accept(quoted_string_tests[1], quoted_string_tests[2][2][0], quoted_string_tests[2][2][1], quoted_string_tests[2][2][2])
def test_quoted_string_tests_nfa_3():
  """Quoted string stes - input 3"""
  assert_nfa_accept(quoted_string_tests[1], quoted_string_tests[2][3][0], quoted_string_tests[2][3][1], quoted_string_tests[2][3][2])
def test_quoted_string_tests_dfa_3():
  """Quoted string stes - input 3"""
  assert_dfa_accept(quoted_string_tests[1], quoted_string_tests[2][3][0], quoted_string_tests[2][3][1], quoted_string_tests[2][3][2])
def test_cpp_style_comment_tests_nfa_0():
  """C++ style comment - input 0"""
  assert_nfa_accept(cpp_style_comment_tests[1], cpp_style_comment_tests[2][0][0], cpp_style_comment_tests[2][0][1], cpp_style_comment_tests[2][0][2])
def test_cpp_style_comment_tests_dfa_0():
  """C++ style comment - input 0"""
  assert_dfa_accept(cpp_style_comment_tests[1], cpp_style_comment_tests[2][0][0], cpp_style_comment_tests[2][0][1], cpp_style_comment_tests[2][0][2])
def test_cpp_style_comment_tests_nfa_1():
  """C++ style comment - input 1"""
  assert_nfa_accept(cpp_style_comment_tests[1], cpp_style_comment_tests[2][1][0], cpp_style_comment_tests[2][1][1], cpp_style_comment_tests[2][1][2])
def test_cpp_style_comment_tests_dfa_1():
  """C++ style comment - input 1"""
  assert_dfa_accept(cpp_style_comment_tests[1], cpp_style_comment_tests[2][1][0], cpp_style_comment_tests[2][1][1], cpp_style_comment_tests[2][1][2])
def test_cpp_style_comment_tests_nfa_2():
  """C++ style comment - input 2"""
  assert_nfa_accept(cpp_style_comment_tests[1], cpp_style_comment_tests[2][2][0], cpp_style_comment_tests[2][2][1], cpp_style_comment_tests[2][2][2])
def test_cpp_style_comment_tests_dfa_2():
  """C++ style comment - input 2"""
  assert_dfa_accept(cpp_style_comment_tests[1], cpp_style_comment_tests[2][2][0], cpp_style_comment_tests[2][2][1], cpp_style_comment_tests[2][2][2])
