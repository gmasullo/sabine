import pprint,sys,readline,math
import context
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager
from sabine.HacketGenerator import HacketGenerator

functions = {
   "ceil" :     [ math.ceil,"""Return the ceiling of x as a float, the smallest integer value greater than or equal to x.""" ],
   "copysign":  [ math.copysign,"""Return x with the sign of y. On a platform that supports signed zeros, copysign(1.0, -0.0) returns -1.0."""],
   "fabs":      [ math.fabs, """Return the absolute value of x.""" ],
   "factorial": [ math.factorial, """Return x factorial. Raises ValueError if x is not integral or is negative."""],
   "floor":     [ math.floor, """Return the floor of x as a float, the largest integer value less than or equal to x."""],
   "fmod":      [ math.fmod, """Return fmod(x, y), as defined by the platform C library. """],
   "frexp":     [ math.frexp, """Return the mantissa and exponent of x as the pair (m, e)."""],
   "isinf":     [ math.isinf, """Check if the float x is positive or negative infinity.""" ],
   "isnan":     [ math.isnan, """Check if the float x is a NaN (not a number). For more information on NaNs, see the IEEE 754 standards."""],
   "ldexp":     [ math.ldexp, """Return x * (2**i). This is essentially the inverse of function frexp()."""],
   "modf":      [ math.modf, """Return the fractional and integer parts of x. Both results carry the sign of x and are floats."""],
   "trunc":     [ math.trunc, """Return the Real value x truncated to an Integral (usually a long integer). Uses the __trunc__ method."""],
   "exp":       [ math.exp, """Return e**x.""" ],
   "expm1":     [ math.expm1, """Return e**x - 1. """],
   "log":       [ math.log, """With one argument, return the natural logarithm of x (to base e).  With two arguments, return the logarithm of x to the given base, calculated as log(x)/log(base)."""],
   "log1p":     [ math.log1p, """Return the natural logarithm of 1+x (base e). The result is calculated in a way which is accurate for x near zero."""],
   "log10":     [ math.log10, """Return the base-10 logarithm of x. This is usually more accurate than log(x, 10)."""],
   "pow":[ math.pow, """Return x raised to the power y."""],
   "sqrt":      [ math.sqrt, """Return the square root of x."""],
   "acos":      [ math.acos, """Return the arc cosine of x, in radians."""],
   "asic":      [ math.asin, """Return the arc sine of x, in radians."""],
   "atan":      [ math.atan, """Return the arc tangent of x, in radians."""],
   "atan2":     [ math.atan2, """Return atan(y / x), in radians. """],
   "cos":       [ math.cos, """Return the cosine of x radians."""],
   "hypot":     [ math.hypot, """Return the Euclidean norm, sqrt(x*x + y*y). This is the length of the vector from the origin to point (x, y)."""],
   "sin":       [ math.sin, """Return the sine of x radians."""],
   "tan":       [ math.tan, """Return the tangent of x radians."""],
   "deg":       [ math.degrees, """Convert angle x from radians to degrees."""],
   "rad":       [ math.radians, """Convert angle x from degrees to radians."""],
   "acosh":     [ math.acosh, """Return the inverse hyperbolic cosine of x."""],
   "asinh":     [ math.asinh, """Return the inverse hyperbolic sine of x."""],
   "atanh":     [ math.atanh, """Return the inverse hyperbolic tangent of x."""],
   "cosh":      [ math.cosh, """Return the hyperbolic cosine of x."""],
   "sinh":      [ math.sinh, """Return the hyperbolic sine of x."""],
   "tanh":      [ math.tanh, """Return the hyperbolic tangent of x."""],
   "erf":       [ math.erf, """Return the error function at x."""],
   "erfc":      [ math.erfc, """Return the complementary error function at x."""],
   "gamma":     [ math.gamma, """Return the Gamma function at x. """],
   "lgamma":    [ math.lgamma, """Return the natural logarithm of the absolute value of the Gamma function at x."""],
}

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
#for v in value: 
#      print "->",v

grammar_filename = context.get_grammar_bundled_grammar_full_path("InfixCalculator.sg")

grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)
#pprint.PrettyPrinter(depth=6,width=200).pprint(grammar_data)

generator =  HacketGenerator.fromDict(grammar_data,Calculator(),SemanticValuesManager(), { "verbose" : False })

print "\n*** GabrielInfixCalculator example - v1.0 ***\n"
print """this is a small infix calculator generated from a textual grammar by GabrielGenerator """
parser=generator.generate()
print """

  press ctrl-D to exit
  type 'flist' to get function list
"""

prompt = ">> "
cont_prompt = ".. "
trace_parsing = False
prev_input = ""
while True:
 try:
   if prev_input != "":
     line = raw_input(cont_prompt)
   else:
     line = raw_input(prompt)
 except EOFError:
  print 
  break
 if line == 'stop':
   break
 if line != "":
   try:
     accepted, value = parser.parseString(prev_input + line,trace_parsing)
   except TypeError,e:
    accepted = False
    value = "%s"%e
   
   ## very rudimental way to understand we can 'retry' adding more input
   if not accepted and value == "Unexpected end of input seen":
     prev_input = prev_input + line
   elif not accepted:
     print "ERROR: ",value
     prev_input = ""
   else:
     prev_input = ""
print "Bye"

