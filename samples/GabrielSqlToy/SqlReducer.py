import Schema
import sqltoy.DotCommand as DotCommand

class SqlReducer:
  def __init__(self):
    self.tables = [ ]

  def return_2nd(self,s,values):
    return values[1]
  def reduce_list_head(self,s,values):
    return  [ ]
  def reduce_list_tail(self,s,values):
    values[0].append(values[1])
    return  values[0]
  def reduce_dot_command(self,s,values):
    cmd = values[1]
    arg = values[2]
    return DotCommand(cmd,arg) 
  def reduce_create_table(self,s,values):
    table_name = values[3]
    col_def_list = [ values[5] ]
    col_def_list.extend(values[6])
    table_schema = Schema.TableSchema(table_name,col_def_list)
    self.tables.append(table_schema)
  def reduce_col_def(self,s,values):
    name = values[0]
    tp = values[1]
    ret = Schema.ColumnDef(name,tp)
    return ret
  def reduce_constr_prim_key(self,s,values):
    print ("PRIMARY CLAUSE",values)
  def reduce_constr_confl_clause_null(self,v,values):
    nullable = True
    if values[0] != None:
      nullable = False
    return Schema.ColumnConstraintNull(nullable)

  def reduce_constr_confl_clause_unique(self,v,values):
    assert(False and "Not implemented")

  def reduce_constr_expr(self,v,values):
    assert(False and "Not implemented")
  def reduce_constr_default(self,v,values):
    print ("DEFAULT",values)
  def reduce_constr_collate(self,v,values):
    assert(False and "Not implemented")
  def reduce_col_constraint(self,v,values):
    #print "Col constr",values
    pass
  def accept(self,value):
    return self.tables

  def reduce_literal_record(self,v,values):
    print ("LITERAL RECORD")

  # statements
  def reduce_insert_stmt(self,v,values):
    print ("INSERT STATEMENT",values)


  def  reduce_expr_literal_value(self,v,values):
    print ("literal value",values)


