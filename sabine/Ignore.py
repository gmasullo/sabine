class Ignore:
  def __init__(self):
    pass

class MoreInput:
   def __init__(self):
     pass

class Action(object):
  def __init__(self):
    raise "Action class cannot be instantiated"


class ActionLiteral(Action):
  def __init__(self,text):
    self.text = text


