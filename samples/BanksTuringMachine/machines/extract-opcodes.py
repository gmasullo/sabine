
from cStringIO import StringIO
import sys
#from opcodes import opcodes_operation as op_operation
#from opcodes import opcodes_direct as op_direct

precode = """
machine _6502 {

  options {
    tape_type c64ram
  }
  states : 128 { }
  inputs : 8 { }
  aliases {
    /* the status subparts */
    INT_STATE   = s[0:7]    /* this is the current 'internal state' of the simulated CPU */
    INSTR_REG   = s[24:31]  /* this is the last fetched instruction fisrt byte */
      cc        = s[24:25]  /* masks for most instruction */
      bbb       = s[26:28]  
      aaa       = s[29:31]  
      i_aaa     = i[5:7]  
      i_bbb     = i[2:4]  
      i_cc      = i[0:1]  
      i_bbbcc    = i[0:4]  
      s_xx      = s[30:31]    /* masks for conditional branches:  */
      s_y       = s[29] 
      s_con     = s[0:4]
      i_xx      = i[6:7]
      i_y       = i[5]
      i_con     = i[0:4]

    A           = s[32:39]  /* this is the accumilator */
    X           = s[40:47]  /* this is X register      */
    Y           = s[48:55]  /* this is Y register      */

    OP1         = s[56:63]    /* second instrct byte     */
    OP2         = s[64:71]    /* second instrct byte     */
    OP16        = s[56:71]

    STREG       = s[72:79]    /* status regiter */
         FLG_S  = s[79]
         FLG_V  = s[78]
         FLG_B  = s[76]
         FLG_D  = s[75]
         FLG_I  = s[74]
         FLG_Z  = s[73]
         FLG_C  = s[72]

    SP          = s[80:87]   /* stack pointer */
    SP_16       = s[80:95]                

    OP_TEMP     = s[96:103]    /* temp inter register     */
    OP_TEMP_HI  = s[104:111]   /* temp inter register     */
    OP_TEMP_16  = s[96:111]    /* temp inter register     */

    /* internal state rapresentation */
    IS_FROM_RESET            = 0  /* ------------------ */
    IS_FETCH_DECODE_INSTR    = 1  /* fetch instruction  */
    IS_FETCH_1               = 2  /* fetch only 1       */
    IS_FETCH_1_of_2          = 3  /* fetch op1 of 2     */
    IS_FETCH_2_of_2          = 4  /* fetch op2 of 2     */
    IS_EXECUTE               = 5  /* execute            */


    /* vector addresses */
    VECT_RESET = 0xfffc     /* reset vector */
  }
  callback halt %{
    TM.halt()
  %}
  callback not_implemented %{
    print(string.format("Not implemented: INSTR_REG: %02x, aaa: %02x, bbb: %02x, cc: %02x, xx=%02x, y=%02x\\n",
          TM.get_alias("INSTR_REG"),
          TM.get_alias("aaa"),
          TM.get_alias("bbb"),
          TM.get_alias("cc"),
          TM.get_alias("s_xx"),
          TM.get_alias("s_y")
          ));
    TM.halt();
  %}
  on_state_not_defined  %{
    print("\\n*****************\\nSTATE NOT DEFINED");
    print(string.format("Registers - INSTR_REG: %02x, aaa: %02x, bbb: %02x, cc: %02x, xx=%02x, y=%02x\\n",
          TM.get_alias("INSTR_REG"),
          TM.get_alias("aaa"),
          TM.get_alias("bbb"),
          TM.get_alias("cc"),
          TM.get_alias("s_xx"),
          TM.get_alias("s_y")
          ));
    print(string.format("Flags - S:%x, V: %x, B: %x, D: %x, I:%x, Z:%x, C:%x\\n",
          TM.get_alias("FLG_S"),
          TM.get_alias("FLG_V"),
          TM.get_alias("FLG_B"),
          TM.get_alias("FLG_D"),
          TM.get_alias("FLG_I"),
          TM.get_alias("FLG_Z"),
          TM.get_alias("FLG_C")
          ));
    print(string.format("INT_STATE: %02x, HEAD POSITION: %04x",
          TM.get_alias("INT_STATE"), TM.get_head_position()))
  %}
  on_interrupt  %{
    print("\\n*****************\\nINTERRUPTED");
    print(string.format("Registers - INSTR_REG: %02x, aaa: %02x, bbb: %02x, cc: %02x, xx=%02x, y=%02x\\n",
          TM.get_alias("INSTR_REG"),
          TM.get_alias("aaa"),
          TM.get_alias("bbb"),
          TM.get_alias("cc"),
          TM.get_alias("s_xx"),
          TM.get_alias("s_y")
          ));
    print(string.format("INT_STATE: %02x, HEAD POSITION: %04x",
          TM.get_alias("INT_STATE"), TM.get_head_position()))
  %}
  on_step_begin  %{
    is = TM.get_alias("INT_STATE");

    if is == TM.get_alias("IS_FETCH_DECODE_INSTR") then
      op_used = 0
      io.write(string.format("%04X: ",TM.get_head_position()))
      io.write(string.format("[A:%02X X:%02X Y:%02X Z:%d S:%d C:%d SP:%02X] ",
            TM.get_alias("A"),
            TM.get_alias("X"),
            TM.get_alias("Y"),
            TM.get_alias("FLG_Z"),
            TM.get_alias("FLG_S"),
            TM.get_alias("FLG_C"),
            TM.get_alias("SP")
            ));
    elseif is == TM.get_alias("IS_EXECUTE") then
      io.write(string.format("%02X ",TM.get_alias("INSTR_REG")))
      if op_used == 0 then
        io.write("       ")
      elseif op_used == 1 then
        io.write(string.format("%02X     ",
           TM.get_alias("OP1")))
      elseif op_used == 2 then
        io.write(string.format("%02X %02X  ",
           TM.get_alias("OP1"),
           TM.get_alias("OP2")))
      end
    end
  %}
  on_step_end  %{
    is = TM.get_alias("INT_STATE");
    if is == TM.get_alias("IS_FETCH_1")  then
      op_used = 1
    elseif is == TM.get_alias("IS_FETCH_1_of_2") then
      op_used = 2
    elseif is == TM.get_alias("IS_EXECUTE") then
      addr = 0xc1;
      value_1 = TM.read_at(addr);
      addr = addr + 1;
      value_2 = TM.read_at(addr);
      --print(string.format("MEM[%04X] = %02X%02X",addr-1,value_2,value_1))
    end
  %}
  table {
    lookup INT_STATE {
      IS_FROM_RESET -> 
          /* this state is only to jump to selected start address */
          OP1 = @ VECT_RESET,
          OP2 = @ (VECT_RESET+1),
          SP_16 = 0x01ff,
          hp = OP16, 
          INT_STATE = IS_FETCH_DECODE_INSTR
          -- n
      IS_FETCH_1             -> OP1 = i, INT_STATE = IS_EXECUTE       -- r
      IS_FETCH_1_of_2        -> OP1 = i, INT_STATE = IS_FETCH_2_of_2  -- r
      IS_FETCH_2_of_2        -> OP2 = i, INT_STATE = IS_EXECUTE       -- r
      IS_FETCH_DECODE_INSTR {
         i = 0x20 ->
            INSTR_REG = i,
            INT_STATE = IS_FETCH_1_of_2
             -- r
        i = 0x60 ->
            INSTR_REG = i,
            INT_STATE = IS_EXECUTE
            -- r
        i = 0x00 ->
            INSTR_REG = i,
            INT_STATE = IS_EXECUTE
            -- r
        lookup i_bbbcc {
          /* i_cc = 0b01 */
            0b00001  -> /* (zero page,X) */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b00101  -> /* zero page */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b01001  -> /* #immediate */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b01101  -> /* absolute */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1_of_2
              -- r 
            0b10001  -> /* (zero page),Y */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b10101  -> /* zero page,X */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b11001  -> /* absolute,Y */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1_of_2
              -- r 
            0b11101  -> /* absolute,X */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1_of_2
              -- r 
            /* cc = 0b10 */
            0b000010 -> /* immediate */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b00110  -> /* zero page */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r
            0b01010  -> /* accumulator  */
              INSTR_REG = i,
              INT_STATE = IS_EXECUTE
              -- r
            0b01110  -> 
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1_of_2
              -- r
            0b10110  -> /* zero page,X  */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r

            0b11010  -> /* ???? */
              INSTR_REG = i,
              INT_STATE = IS_EXECUTE
              -- r

            /* 0b00 */ 
            0b00000 ->  /* immediate */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b00100 ->  /* zero page */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b01000 ->  /* implicit */
              INSTR_REG = i,
              INT_STATE = IS_EXECUTE
              -- r 
            0b01100 ->  /* absolute*/
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1_of_2
              -- r 
            0b10000 ->   /* conditional branches */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r
            0b10100 ->  /* zero page, X */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1
              -- r 
            0b11000 ->  /* is this implicit for every value of aaa ???? */
              INSTR_REG = i,
              INT_STATE = IS_EXECUTE
              -- r 
            0b11100 ->  /* absolute, X */
              INSTR_REG = i,
              INT_STATE = IS_FETCH_1_of_2
              -- r 
        }
      }

"""

hexes = [ None ] * 256
opcodes = { }
addrmodes = { }

addrmode_prepare = {
  'Accumulator': """,
""",
  'Implicit': "",
  'Immediate': "",
  'Absolute': None,
  'Zero Page': """
     OP2 = 0
""",
  'Relative': "",
  'Absolute,X': """
     OP16 = OP16 + (X ^ 16)
""",
  'Absolute,Y': """
     OP16 = OP16 + (Y ^ 16)
""",
  'Zero Page,X': """
    OP2 = 0
    OP16 = OP16 + (X ^ 16)
""",
  'Zero Page,Y': """
     OP2 = 0
     OP16 = OP16 + (Y ^ 16)
""",
  '(Indirect,X)': """
     OP_TEMP_HI = 0
     OP_TEMP    = OP1 + X
     OP1 = @OP_TEMP_16
     OP_TEMP = OP_TEMP + 1
     OP2 = @OP_TEMP_16
""",
  '(Indirect),Y': """
    OP2 = 0
    OP_TEMP = @OP16
    OP1 = OP1 + 1
    OP_TEMP_HI = @OP16
    OP_TEMP = OP_TEMP + Y
""",
  'Indirect': None
}

addrmode_store = {
  'Accumulator': """,
""",
  'Implicit': "",
  'Immediate': "",
  'Absolute': """
     @OP16 = %REG%
""",
  'Zero Page': """
     OP2 = 0
     @OP16 = %REG% 
""",
  'Relative': "",
  'Absolute,X': """
     OP16 = OP16 + (X ^ 16)
     @OP16 = %REG% 
""",
  'Absolute,Y': """
     OP16 = OP16 + (Y ^ 16)
     @OP16 = %REG% 
""",
  'Zero Page,X': """
    OP2 = 0
    OP16 = OP16 + (X ^ 16)
    @OP16 = %REG% 
""",
  'Zero Page,Y': """
     OP2 = 0
     OP16 = OP16 + (Y ^ 16)
     @OP16 = %REG% 
""",
  '(Indirect,X)': """
     OP_TEMP_HI = 0
     OP_TEMP    = OP1 + X
     OP1 = @OP_TEMP_16
     OP_TEMP = OP_TEMP + 1
     OP2 = @OP_TEMP_16
     @OP16 = %REG% 
""",
  '(Indirect),Y': """
    OP2 = 0
    OP_TEMP = @OP16
    OP1 = OP1 + 1
    OP_TEMP_HI = @OP16
    OP_TEMP = OP_TEMP + Y
    @OP_TEMP_16 = %REG%
""",
  'Indirect': None
}

addrmode_load = {
  'Accumulator': "",
  'Implicit': "",
  'Immediate': """
    %REG% = OP1
""",
  'Absolute': """
    %REG% = @OP16
    """,
  'Zero Page': """
     OP2 = 0
     %REG% = @OP16
""",
  'Relative': """
    OP16 = hp + (OP1 ^! 16)
    OP1 = @OP16
""",
  'Absolute,X': """
     OP16 = OP16 + (X ^ 16)
     %REG% = @OP16
""",
  'Absolute,Y': """
     OP16 = OP16 + (Y ^ 16)
     %REG% = @OP16
""",
  'Zero Page,X': """
    OP2 = 0
    OP16 = OP16 + (X ^ 16)
    %REG% = @OP16
""",
  'Zero Page,Y': """
     OP2 = 0
     OP16 = OP16 + (Y ^ 16)
     %REG% = @OP16
""",
  '(Indirect,X)': """
     OP_TEMP_HI = 0
     OP_TEMP    = OP1 + X
     OP1 = @OP_TEMP_16
     OP_TEMP = OP_TEMP + 1
     OP2 = @OP_TEMP_16
     %REG% = @OP16
""",
  '(Indirect),Y': """
    OP2 = 0
    OP_TEMP = @OP16
    OP1 = OP1 + 1
    OP_TEMP_HI = @OP16
    OP_TEMP = OP_TEMP + Y
    %REG% = @OP_TEMP_16
""",
  'Indirect': """
    OP_TEMP_HI = @OP16
    OP1 = OP1 + 1
    OP_TEMP = @OP16
    OP_TEMP_16 = @OP_TEMP_16
"""
}


def generate_cond_jump_clear(reg):
  return [
    "%s = 0 -> " % reg,
    "hp = hp + (OP1 ^! 16),",
    "INT_STATE = IS_FETCH_DECODE_INSTR"
    "-- n",
    "%s = 1 -> A = A," % reg,
    "INT_STATE = IS_FETCH_DECODE_INSTR"
    "-- n",
  ]

def generate_cond_jump_set(reg):
  return [
    "%s = 1 -> " % reg,
    "hp = hp + (OP1 ^! 16),",
    "INT_STATE = IS_FETCH_DECODE_INSTR"
    "-- n",
    "%s = 0 -> A = A," % reg,
    "INT_STATE = IS_FETCH_DECODE_INSTR"
    "-- n",
  ]

def generate_set_sign(reg):
  lines = [ ]
  code = StringIO("FLG_S = (%REG% & 0x80) != 0")
  for line in code:
    line = line.strip().replace("%REG%",reg)
    if line == "":
      continue
    lines.append(line)
  return lines

def generate_set_zero(reg):
  lines = [ ]
  code = StringIO("FLG_Z = %REG% == 0")
  for line in code:
    line = line.strip().replace("%REG%",reg)
    if line == "":
      continue
    lines.append(line)
  return lines

def generate_load(addrm,reg):
  lines = [ ]
  code = StringIO(addrmode_load[addrm])
  for line in code:
    line = line.strip().replace("%REG%",reg)
    if line == "":
      continue
    lines.append(line)
  return lines

def generate_store(addrm,reg):
  code = StringIO(addrmode_store[addrm])
  lines = [ ]
  for line in code:
    line = line.strip().replace("%REG%",reg)
    if line == "":
      continue
    lines.append(line)
  return lines

def parse_line(line,addr_mode):
  if "%LOAD%" in line:
    v = line.split()
    assert(len(v) == 2)
    reg = v[1]
    return True, generate_load(addr_mode,reg)
  elif "%SET_ZERO%" in line:
    v = line.split()
    assert(len(v) == 2)
    reg = v[1]
    return True, generate_set_zero(reg)
  elif "%SET_SIGN%" in line:
    v = line.split()
    assert(len(v) == 2)
    reg = v[1]
    return True, generate_set_sign(reg)
  elif "%BR_SET%" in line:
    v = line.split()
    assert(len(v) == 2)
    reg = v[1]
    return True, generate_cond_jump_set(reg)
  elif "%BR_CLR%" in line:
    v = line.split()
    assert(len(v) == 2)
    reg = v[1]
    return True, generate_cond_jump_clear(reg)
  elif "%STORE%" in line:
    v = line.split()
    assert(len(v) == 2)
    reg = v[1]
    return True, generate_store(addr_mode,reg)
  else:
    return False, [line]



def parse_set_of_lines(set_of_lines,addrm):
  done = False
  assert(len(set_of_lines) != 0)
  while not done:
    lines = [ ]
    for line in set_of_lines:
      line = line.strip()
      if line == "":
        continue
      parsed, subset = parse_line(line,addrm)
      done = done or not parsed
      lines.extend(subset)
    set_of_lines = lines
    
    if len(set_of_lines) == 0:
      print "No code generated for '%s'"%addrm
      sys.exit(1)
    assert(len(set_of_lines) != 0)
  return lines

def generate_code(outf,opc,_code):
  addr_modes = opcodes[opc]

  for info in addr_modes:
    hx = info[0]
    addrm = info[1]
    assert(hx != 0x20)
    outf.write("  0x%02x ->\n"%hx)
    outf.write("     /* %s %s */\n"%(opc,addrm))
    if hx in op_direct:
      code = StringIO(op_direct[hx])
    else:
      code = StringIO(_code)
    lines = parse_set_of_lines(code,addrm)

#    for line in code:
#      line = line.strip()
#      if line == "":
#        continue
#      lines.extend(parse_line(outf,line,addrm))
    for line in lines:
      line = line.strip()
      if line[-2:] == "->" or line[-4:] == "-- n":
        outf.write("      %s\n"%line)
      else:
        outf.write("      %s,\n"%line)
    outf.write("INT_STATE = IS_FETCH_DECODE_INSTR\n-- n\n")

def get_par(line):
   v = line.split()
   assert(len(v) == 2)
   return  v[1]

class OpcodeLines:
  def __init__(self,opcode,direct=False):
    self.lines = [ ]
    self.opcode = opcode
    self.direct = direct
  def append_line(self,line):
    self.lines.append(line)

  def is_good(self):
    return len(self.lines) > 0

  def generate(self,outf,label=None):
    print "Generating: '%s'"%self.opcode
    if  len(self.lines) == 0:
      print "No code for this opcode"
      sys.exit(1)
    if self.direct:
      print "lines:",self.lines
      outf.write("0x%02X -> /* %s */\n"%(self.opcode,label))
      lines = self.lines
      for l in lines:
        outf.write("  %s,\n"%l)
      outf.write("  %%{ print(\"%s\") %%},\n"%label)
      outf.write("  INT_STATE = IS_FETCH_DECODE_INSTR\n-- n\n")
    else:
      addr_modes = opcodes[self.opcode]
      for cp in addr_modes:
        hx = cp[0]
        addrm = cp[1]
        outf.write("0x%02X -> /* %s %s */\n"%(hx,self.opcode,addrm))
        lines = parse_set_of_lines(self.lines,addrm)
        for l in lines:
          outf.write("  %s,\n"%l)
        outf.write("  %%{ print(\"%s\") %%},\n"%self.opcode)
        outf.write("  INT_STATE = IS_FETCH_DECODE_INSTR\n-- n\n")

class GroupLines:
  def __init__(self,opcode):
    self.lines = [ ]
    self.opcode = opcode
  def append_line(self,line):
    self.lines.append(line)
  def is_good(self):
    return len(self.lines) == 1
  def generate(self,outf,label):
    addr_modes = opcodes[self.opcode]
    for cp in addr_modes:
      hx = cp[0]
      addrm = cp[1]
      lines = parse_line(self.lines[0],addrm)[1]
      outf.write("0x%02X { /* %s %s */\n"%(hx,self.opcode,addrm))
      for line in lines:
        line = line.strip()
        outf.write("  %s\n"%line)
      outf.write("}\n")

def load_definitions():
  with open("opcodes-operation.txt") as f:
    current_opcode = None
    generated = { }
    for line in f:
      line = line.strip()
      if line == "":
        continue
      if line.startswith("*opcode"):
        current_opcode = get_par(line)
        if generated.has_key(current_opcode):
          print "Opcode %s already defined"%current_opcode
          sys.exit(1)
        generated[current_opcode] = OpcodeLines(current_opcode)
      elif line.startswith("*group"):
        current_opcode = get_par(line)
        if generated.has_key(current_opcode):
          print "Opcode %s already defined"%current_opcode
          sys.exit(1)
        generated[current_opcode] = GroupLines(current_opcode)
      elif line.startswith("*direct"):
        current_opcode = int(get_par(line),0)
        if generated.has_key(current_opcode):
          print "Direct %s already defined"%current_opcode
          sys.exit(1)
        generated[current_opcode] = OpcodeLines(current_opcode,direct=True)
      else:
        assert(line[0] != '*')
        assert(current_opcode != None)
        generated[current_opcode].append_line(line)
  return generated

def generate_machine(outf):
  outf.write("/* MACHINE */\n")
  outf.write(precode)
  outf.write("IS_EXECUTE {\nlookup INSTR_REG {\n")
  definitions = load_definitions()
  not_generated = { }
  for opcode in opcodes:
    for ent in opcodes[opcode]:
      hx = ent[0]
      addrm = ent[1]
      if hx in definitions: # direct 
        obj = definitions[hx]
      elif opcode in definitions:
        obj = definitions[opcode]
      else:
        print "Opcode '%s' not defined"%opcode
        sys.exit(1)
      if obj.is_good():
        obj.generate(outf,label=opcode)
      else:
        not_generated[opcode] = "YES"
  outf.write("}\n")
  outf.write("}\n")
  outf.write("}\n")
  outf.write("}\n")
  with open("rom.txt") as f:
    for line in f:
      outf.write("%s"%line)
  outf.write("}\n")

  for o in not_generated:
    print "No code for '%s'"%o


def generate_machine_old(outf):
  outf.write("/* MACHINE */\n")
  f.write(precode)
  not_implemented_opcodes =  [ ]


  outf.write("IS_EXECUTE {\nlookup INSTR_REG {\n")
  for opcode in op_operation:
    if opcode.has_key("code"):
      code = opcode["code"]
      opc = opcode["name"]
      generate_code(outf,opc,code)
    else:
      not_implemented_opcodes.append(opcode)
  outf.write("}\n}\n")
  
  outf.write("/* not implemented %d opcodes \n"%len(not_implemented_opcodes))
  for opc in not_implemented_opcodes:
    outf.write("%s\n"%opc["name"])
  outf.write("*/\n")
  

def generate_entry_addrm(addrm):
  if addrm not in addrmodes:
    print "Missing code for address mode '%s'"%addrm
    print "Used by: ",addrmodes[addrm]
    exit(1)
  if addrmode_operation[addrm] is None:
    print "Missing code for address mode '%s'"%addrm
    print "Used by: ",addrmodes[addrm]
    exit(1)

  s = StringIO(addrmode_operation[addrm])
  lines = [ ]
  for line in s:
    line = line.rstrip('\n')
    if line == "":
      continue
    str =  ("%s"%line).strip() 
    lines.append(str)
  return lines


def generate_table_entry(hx):
  if hexes[hx] == None:
    return
  opc = hexes[hx][0]
  addrm = hexes[hx][1]
  assert(op_operation.has_key(opc))
  md = op_operation[opc]
  str =  "0x%02x { /* %s - %s  */" % (hx,opc,addrm)
  print str
  lines = generate_entry_addrm(addrm)
  str = ",\n".join(lines)
  print str
  str =  "}"
  print str

def generate_table():
  for opc in op_operation:
    if opc != "LDA" and opc != "LDX" and opc != "STX" and opc != "STA":
      continue
    info = op_operation[opc]
    entries = opcodes[opc]
    _dir = info["dir"]
    print "Generating for '%s' direction '%s'"%(opc,_dir)
    for entry in entries:
      mc = entry[0]
      mode = entry[1]
      print "  addressing mode: '%s'"%mode
      if _dir == "in":
        pass
      elif _dir == "out":
        pass
      else:
        assert(0);

   



def print_addrmodes():
  print "addrmode_operation = {"
  for am in addrmodes:
    print " '%s': None,"%am
  print "}"

def generate_opcodes():
  opcodes_operation = [ ]
  print "opcodes_operation = ["
  for am in opcodes:
    print " { "
    print "    'name' : '%s',"%am
    print "    'flags' : [ ],"
    print "    'oper' : None,"
    print "    'reg' : None,"
    print "    'dir' : None,"
    print "    'reg' : None"
    print " },"
  print "]"
  

def add_opcode(hx,opc,addrm):
  if opcodes.has_key(opc):
    opcodes[opc].append([hx,addrm])
  else:
    opcodes[opc] = [[hx,addrm]]

def add_hex(hx,opc,addrm):
  assert(hexes[hx] is None)
  hexes[hx] = [opc,addrm]

def add_addrm(hx,opc,addrm):
  if addrmodes.has_key(addrm):
    addrmodes[addrm].append([hx,opc])
  else:
    addrmodes[addrm] = [[hx,opc]]

def handle_code(hx,strstr):
  if hx == "" or strstr == "":
    return
  if strstr == "Future Expansion":
    return
  idx = int(hx,16)
  addrmode = 0
  v = strstr.split("-")
  assert(len(v) == 2 or len(v) == 1)
  if len(v) == 1:
    opc = v[0]
    addrm = "Implicit"
  else:
    opc = v[0].strip()
    addrm = v[1].strip()
  add_opcode(idx,opc,addrm)
  add_hex(idx,opc,addrm)
  add_addrm(idx,opc,addrm)

with open("opcodes.txt") as f:
  for line in f:
    line = line.rstrip('\n')
    hex1 = line[8:10].strip()
    opc1 = line[13:39].strip()
    hex2 = line[40:42].strip()
    opc2 = line[45:71].strip()
    handle_code(hex1,opc1)
    handle_code(hex2,opc2)


with open("c64.turing","w") as f:
  generate_machine(f)





