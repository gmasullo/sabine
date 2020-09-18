from copy import deepcopy,copy

class Stream(object):
  def getc(self):
    return None
  def ungetc(self,ch):
    pass
  def rewind(self):
    pass
  def eof(self):
    return False

class StringStream(Stream):
  def __init__(self,string):
    self.string = copy(string)
    self.pos = 0
    self.string_size = len(string)
  def getc(self):
    if self.pos < self.string_size:
      ret = self.string[self.pos]
      self.pos = self.pos + 1
    else:
      ret = None
    return ret
  def ungetc(self,ch):
    # TODO: should check that ch is a 1 char string (either raise an exception)
    if self.pos > 0:
      self.pos = self.pos - 1
  def eof(self):
    return self.pos >= self.string_size

class FileStream(Stream):
  def __init__(self,filename):
    self.file = open(filename)
    self.ungetbuf = None
    self.eof_reached = False
  def getc(self):
    if self.ungetbuf != None:
      ch = self.ungetbuf
      self.ungetbuf = None
    else:
      ch = self.file.read(1)
      if ch == None:
         self.eof_reached = True
      if ch == "":
        ch = None
    return ch
  def ungetc(self,ch):
    # TODO: should check that ch is a 1 char string (either raise an exception)
    self.ungetbuf = ch
  def eof(self):
    return self.eof_reached
