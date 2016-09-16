"""
  This module is a collection of NFA matching miscellanous tokens.

  - c_indentifier
  - float_const

"""
from nfa import NFA



def int_const(accepting_action=None):
  """
    Return a NFA macthing a base 10 integer constant (as recognized by c)
    {NZ}{D}*{IS}?       { return I_CONSTANT; }
  """
  NZ = NFA.chars_set([["1","9"]])
  D = NFA.digit()
  U = NFA.chars_set(["u","U"])
  L = NFA.alternative(["l","L","ll","LL"])
  IS_1 = NFA.sequence([U,NFA.optional(L)])
  IS_2 = NFA.sequence([L,NFA.optional(U)])
  IS = NFA.alternative([IS_1,IS_2])
  return NFA.sequence([NZ, NFA.star(D), NFA.optional(IS)],accepting_action)


def space(accept_data=None):
  return NFA.chars_set([" ","\t","\n","\v","\f","\r"],accept_data)

def escape_seq(accept_data=None):
  return NFA.sequence(
      [NFA.i('\\'), NFA.alternative(["\\","t","n","v","f","r"])],accept_data)

def char_const(accept_data=None):
  return NFA.sequence(
      [NFA.i("'"),
      NFA.alternative([escape_seq(),NFA._print()]),
      NFA.i("'")],accept_data)

def c_identifier(accepting_action=None):
  """ 
      Return a NFA matching a c identifier.
  """
  return NFA.sequence([
      NFA.chars_set([["a","z"],["A","Z"], "_"]),
      NFA.star(NFA.chars_set([["a","z"],["A","Z"], ["0","9"],"_"]))],accepting_action)

def float_const(accepting_action=None):
  """ 
    Return a NFA matching a float constant (according to c syntax)
    Based on lex source file for c programming language:

       {D}+{E}{FS}?        { return F_CONSTANT; }
       {D}*"."{D}+{E}?{FS}?      { return F_CONSTANT; }
       {D}+"."{E}?{FS}?      { return F_CONSTANT; }
  """
     
  float_suffix = NFA.alternative(["f","F","l","L"])

  float_const_1 = NFA.sequence([ 
      NFA.plus(NFA.digit()),"E",float_suffix
  ])

  float_const_2 = NFA.sequence([ 
      NFA.star(NFA.digit()),".",NFA.plus(NFA.digit()),NFA.optional("E"),NFA.optional(float_suffix)
  ])

  float_const_3 = NFA.sequence([ 
      NFA.plus(NFA.digit()),".",NFA.optional("E"),NFA.optional(float_suffix)
  ])

  return NFA.alternative([
    float_const_1,
    float_const_2,
    float_const_3],accepting_action)

