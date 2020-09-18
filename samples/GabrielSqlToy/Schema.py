from copy import copy,deepcopy
from RedBlackTree import RBTree

class ColumnConstraint(object):
  def __init__(self):
    pass


class ColumnConstraintPrimaryKey(ColumnConstraint):
  def __init__(self):
    pass

class ColumnConstraintNull(ColumnConstraint):
  def __init__(self,nullable):
    self.nullable = nullable
  def __repr__(self):
    if self.nullable:
      return "NULL"
    else:
      return "NOT NULL"

class ColumnDef(object):
  def __init__(self,name,type,constraints=[]):
    self.name = name
    self.type = type
    self.constraints = copy(constraints)

  def __repr__(self):
    return "%s %s"%(self.name,self.type)


class TableSchema(object):
  def __init__(self,name,columns):
    self.columns = deepcopy(columns)
    self.name = name

  def describe(self):
    print ("TABLE %s"%(self.name))
    for col_def in self.columns:
      print ("  -- ",col_def)

  def __repr__(self):
    return "table:%s"%self.name

  def __str__(self):
    return "table:%s"%self.name
