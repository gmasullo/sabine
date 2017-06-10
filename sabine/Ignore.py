class Ignore:
  def __init__(self):
    pass

class MoreInput:
   def __init__(self):
     pass

class Action(object):
  def __init__(self):
    raise "Action class cannot be instantiated"
  def get_text(self):
    raise "Action class cannot be instantiated, directly"


class ActionLiteral(Action):
  def __init__(self,text):
    self.text = text
  def get_text(self):
    return self.text

class ContextDepToken(Action):
  def __init__(self,tokens,action):
    self.tokens = tokens
    self.action = action



