"""
  Banks tokenizer  is the basic tokenizer included into Banks generated parsers.
"""


class Tokenizer:
  def __init__(self,tables):
    self.tables = transition_table
    self.state = 0

  def next_token(self,stream,next_token):
    state_idx = 0
    buf = ""
    start_loc = loc.copy()
    if stream.eof():
      next_token.token = "$end"
      next_token.buf = buf
      next_token.start_loc = start_loc
      next_token.end_loc = start_loc
      next_token.sem_value = None
      return True

    while True:
      assert(state_idx < len(self.token_state_transitions))
      state = self.token_state_transitions[state_idx]
      ch = stream.getc()
      if ch != None:
        ch_idx = ord(ch) 
      else:
        if state_idx == 0:
          next_token.token = "$end"
          next_token.buf = buf
          next_token.start_loc = start_loc
          next_token.end_loc = start_loc
          next_token.sem_value = None
          return True
        ch_idx = -1
      if ch_idx in state:
        state_idx = state[ch_idx]
        buf = buf + ch
        loc.countChar(ch)
      else:
        if ch != None:
          stream.ungetc(ch)
        acc_couple = self.token_accepting_states[state_idx]
        accepting = acc_couple[0]
        data = acc_couple[1]
        if accepting:
          if data.type == Ignore:
            state_idx = 0
            buf = ""
            start_loc = loc.copy()
          else:
            sem_value = None
            if data.conv_func != None:
              sem_value = data.conv_func(buf)
            next_token.token = data.label 
            next_token.buf = buf
            next_token.start_loc = start_loc
            next_token.end_loc = loc
            next_token.sem_value = sem_value
            return True #, data.label,buf,start_loc,sem_value
        else:
          error_text =  "Unexpected char at %s: '%s' (read so far '%s')"%(loc,ch,buf)
          next_token.token = error_text
          next_token.buf = buf
          next_token.start_loc = start_loc
          next_token.end_loc = loc
          next_token.sem_value = None
          return False #, error_text, buf,loc, None


    


    

