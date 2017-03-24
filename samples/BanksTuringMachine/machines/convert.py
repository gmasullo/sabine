# this script convert the c64rom_en.txt file into a format */
# suitable to be used with the turing machine

# This plain text file is formatted so that it can be automatically
# parsed in order to create cross-references etc.
# * Lines starting with "-" is top-level information. The first line
#   is the title. Lines starting with "--" are separators.
# * Lines starting with "#" are internal comments.
# * Lines starting with ".," indicate code to be disassembled.
# * Lines starting with ".:" indicate bytes to be dumped.
# * Comments start at the 33rd column.
# * 32 leading spaces and "***" indicate a heading. (Please leave one
#   line blank above every heading.)
# * Otherwise, 32 leading spaces indicate an overflow comment.
# The encoding is UTF-8.

import sys,string
col_comment=55

def parse_bytes(st):
  idx = 0
  values = []
  while idx < len(st):
    if st[idx] != ' ':
      break
    idx = idx + 1
  while idx < len(st):
    if st[idx] in string.hexdigits:
      assert(st[idx+1] in string.hexdigits)
      values.append(int(st[idx:idx+2], 16))
    else:
      break
    idx = idx + 3 

  if(len(values) == 0):
    print "-->'%s'"%st
    assert(0)
  return values

def parse_code_bytes(st):
  idx = 0
  values = []
  while idx < len(st):
    if st[idx] in string.hexdigits:
      assert(st[idx+1] in string.hexdigits)
      values.append(int(st[idx:idx+2], 16))
    else:
      break
    idx = idx + 3 
  return values

def generate_string(addr,bytes,comment,first_length = col_comment):
  first = "0x%04X: " % addr + ",".join(list(map(lambda x: "0x%02X" % x,bytes)))
  assert(len(first) < first_length)
  first = first + " " * (first_length - len(first))
  return first + "/* %s */" % comment

def generate_code_string(addr,bytes,code,comment,first_length = col_comment):
  first = "0x%04X: " % addr + ",".join(list(map(lambda x: "0x%02X" % x,bytes)))
  assert(len(first) < first_length)
  first = first + " " * (first_length - len(first))
  return first + "/* %s %s */" % (code,comment)

def generate_comment_string(comment,length = 80):
  padding = " " * (length - len(comment))
  return "/* " + comment + padding + " */"

    
def convert(i_filename,o_filename):
  f = open(i_filename, 'r')
  of = open(o_filename, 'w')
  for line in f: ## how to check that end is reached?
    line = line.rstrip('\n')
    if line == "":
      #of.write("\n")
      continue
    elif line[0] == "#": 
      line = line.strip()
      of.write("%s%s\n"%(" "*col_comment,generate_comment_string(line)))
    elif line[0:2] == ".,": # code
      addr = int(line[2:6],16)
      bytes_str = line[7:15]
      code_descr = line[15:32]
      comment = line[32:]
      bytes = parse_bytes(bytes_str)
      of.write("%s\n"% generate_code_string(addr,bytes,code_descr,comment))
    elif line[0:2] == ".:": # data
      addr = int(line[2:6],16)
      bytes_str = line[7:32]
      comment = line[32:]
      bytes = parse_bytes(bytes_str)
      of.write("%s\n"% generate_string(addr,bytes,comment))
    else:
      line = line.strip(" \t")
      of.write("%s%s\n"%(" "*col_comment,generate_comment_string(line)))
  f.close()
  of.close()

      

convert("c64rom_en.txt", "output.txt")
