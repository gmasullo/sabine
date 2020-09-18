from RedBlackTree import RBTree


class Table(object):
  def __init__(self,schema):
    print ("Creating a table from:")
    schema.describe()
    self.tree = RBTree()


