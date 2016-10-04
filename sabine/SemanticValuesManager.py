

def __float_const__(str):
  return float(str)

def __int_const__(str):
  return int(str)

def __string__(str):
  return (str)

def __quoted_string__(str):
  assert(str[0] == "\"" or str[0] == "'")
  assert(str[-1] == "\"" or str[-1] == "'")
  if len(str) == 2:
    return ""
  n = len(str) - 1
  return str[1:n]

def __char_const__(str):
  if len(str) == 3:
    return str[1]
  elif len(str) == 4 and str[1] == '\\':
  # decode escape chars and hex
    if str[2] == "\\":
      return "\\"
    elif str[2] == "t":
      return "\t"
    elif str[2] == "n":
      return "\n"
    elif str[2] == "v":
      return "\v"
    elif str[2] == "f":
      return "\f"
    elif str[2] == "r":
      return "\r"
    else:
      return str[2]

class SemanticValuesManager:
  """
    SemanticValuesManager

    This is an helper class that offers functions to convert
    string data (coming for example from a tokenizer) to 
    types.

    After being instantiated, you can register your semantic type
    as 

        register_semantic_type( <semantic_type_name>, <converter_function> )


    converter_function is a function taking a string and returning the
    related value.

    After, you can access those informations with:
      
        get_converter_function( <semantic_type_name> )

    This function will return None if the semantic type name is not
    known.

    The class comes with the following predefined semantic values, all of them
    have the semantic as in c programming language:

        - "float_const"
        - "int_const"
        - "string_literal"
        - "char_const"
     
  """
  def __init__(self):
    self.database = { 
      "float_const"      : __float_const__,
      "int_const"        : __int_const__,
      "char_const"       : __char_const__,
      "string_literal"   : __quoted_string__,
      "string"           : __string__
    }

  def register_semantic_type(self,type_name,func):
    self.database[type_name] = func

  def get_converter_function(self,type_name):
    if self.database.has_key(type_name):
      return  self.database[type_name]
    return None
