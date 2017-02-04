class SemValueManager(object):
  def  __init__(self):
    pass

  def mapType(self,gramType):
    pass


 
class SemValueCManager(SemValueManager):
  def __init__(self):
    pass

  def mapType(self,gramType):
    if s == "string":
      return "const char *");
    elif s == "string_literal":
      stream.write("const char *");
    elif s == "float_const":
      return "float"
    else:
      raise ValueError("Unhandled semanthic type: '%s'"%s)


