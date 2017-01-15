class Calculator:
  def __init__(self):
    self.name_space = { }
    self.last_results = [ ]

  def print_me(self,s,values):
    print "HHHHHHHH"

  def reduce_list_head(self,s,values):
    return  [ ]
  def reduce_list_tail(self,s,values):
    values[0].append(values[1])
    return  values[0]
  def return_2nd(self,s,values):
    return values[1]
  def calc_func_call(self,s,values):
    func_name = values[0]
    args = values[2]
    if func_name in functions:
      f=functions[func_name][0]
      try:
        ret = f(*args)
      except Exception, e:
        ret = str(e)
    else:
       ret = "Function '%s' not exists"%func_name
    return ret

  def calc_double_star(self,s,values):
    return math.pow(values[0],values[2])
  def calc_plus(self,s,values):
    return values[0] + values[2]
  def calc_minus(self,s,values):
    return values[0] - values[2]
  def calc_star(self,s,values):
    return values[0] * values[2]
  def calc_slash(self,s,values):
    if values[2] != 0:
      return values[0] / values[2]
    return "Division by zero"
  def accept_expr(self,s,values):
    return values[0]
  def read_var(self,s,values):
    var_name = values[0]
    ret = 0
    if var_name == "flist":
      for f in functions:
        print "%10s: %s"%(f,functions[f][1])
    elif var_name in self.name_space:
      ret = self.name_space[var_name]
    return ret
  def set_var(self,s,values):
    var_name = values[0]
    var_value = values[2]
    self.name_space[var_name] = var_value
    return var_value
  def calc_par(self,s,values):
    return values[1]
  def build_list(self,s,values):
    ret = [values[0]]
    ret.extend(values[1])
    return ret
  def accept(self,value):
    print value
