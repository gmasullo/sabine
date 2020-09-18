"""
  This module is a collection of NFA matching miscellanous tokens.

  - c_indentifier
  - float_const

"""
from sabine.nfa import NFA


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
  return NFA.alternative([NFA.sequence([NZ, NFA.star(D), NFA.optional(IS)]),"0"],accepting_action)


def cpp_style_comment(accept_data=None):
  """
    Return a NFA matching a C++ style comment: "//" to end of line
  """
  return NFA.sequence([
      "//",
      NFA.star(dot()),
      "\n"
      ],accept_data)

def quoted_string(accept_data=None):
  return NFA.sequence([
      NFA.i("\""),
      NFA.star(exclude_char_set(["\""])),
      NFA.i("\""),
      ],accept_data)

def single_quoted_string(accept_data=None):
  return NFA.sequence([
      NFA.i("\'"),
      NFA.star(exclude_char_set(["\'"])),
      NFA.i("\'"),
      ],accept_data)

def dot(accept_data=None):
  """
      Return an NFA matching all but ascii values 10 and 13
  """
  return NFA.chars_set([[chr(1),chr(9)],chr(11),chr(12),[chr(14),chr(127)]],accept_data)

def exclude_char_set(char_set,accept_data=None):
  """
    Return an NFA matching everything but the chars in the char set
    NB: It is not matching with chr(13) and chr(10).
  """
  def __split_set(rset,min,max):
    ret = [ ]
    if min > max:
      tmp = min
      min = max
      max = tmp
    for el in rset:
      if type(el) == type([]):
        rmin = ord(el[0])
        rmax = ord(el[1])
      elif type(el) == type(1):
        rmin = ord(el)
        rmax = ord(el)
      if rmin > max or\
         rmax < min:
        ret.append(el)
        continue
      if min > rmin:
        new_min = rmin
        new_max = min - 1
        if new_min == new_max:
          ret.append(chr(new_min))
        else:
          ret.append([chr(new_min),chr(new_max)])
      if max < rmax:
        new_min = max + 1
        new_max = rmax
        if new_min == new_max:
          ret.append(chr(new_min))
        else:
          ret.append([chr(new_min),chr(new_max)])
    return ret
  result_set = [[chr(1),chr(9)],chr(11),chr(12),[chr(14),chr(127)]]
  for el in char_set:
    if type(el) == type([]):
      min, max = ord(el[0]), ord(el[1])
    elif type(el) == type(""):
      min, max =  ord(el), ord(el)
    else:
      raise TypeError("Expected char either array of two chars, found '%s' instead"%el)
    result_set = __split_set(result_set,min,max)
  return NFA.chars_set(result_set,accept_data)


def space(accept_data=None):
  return NFA.chars_set([" ","\t","\n","\v","\f","\r"],accept_data)

def escape_seq(accept_data=None):
  return NFA.sequence(
      [NFA.i('\\'), NFA.alternative(["'","\\","t","n","v","f","r"])],accept_data)

def char_const(accept_data=None):
  return NFA.sequence(
      [NFA.i("'"),
      NFA.alternative([escape_seq(),NFA._print(),NFA.i(" ")]),
      NFA.i("'")],accept_data)

def single_char(accept_data=None):
  return NFA.alternative([escape_seq(),NFA._print()])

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

