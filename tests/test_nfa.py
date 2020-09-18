

from context import sabine

import sys,unittest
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

class NfaDfaTest(unittest.TestCase):
    pass

def test_generator(nfa_under_test, test_parm, test_description):
    def test(self):
        test_description
        match = test_parm[0]
        expected_accept = test_parm[1]
        expected_data = test_parm[2]
        ret = nfa_under_test.run(match)
        actual_accept = ret[0]
        actual_data  = ret[1]
        self.assertEqual(expected_accept,actual_accept)
        if actual_accept:
            self.assertEqual(expected_data,actual_data[0])
    return test


if __name__ == '__main__':
  for t in all_groups:
    group_name = t[0]
    group_description = t[1][0]
    test_nfa = t[1][1]
    test_list = t[1][2]
    n = 0
    for t in test_list:
        test_name = "test_nfa_%s_%d"%(group_name,n)
        test_description = "%s (test #%d, nfa version)"%(group_description,n)
        test_function = test_generator(test_nfa,t,test_description)
        setattr(NfaDfaTest, test_name, test_function)

        test_name = "test_dfa_%s_%d"%(group_name,n)
        test_description = "%s (test #%d, dfa version)"%(group_description,n)
        test_function = test_generator(DFA(test_nfa),t,test_description)
        setattr(NfaDfaTest, test_name, test_function)
        n = n + 1
  unittest.main()

