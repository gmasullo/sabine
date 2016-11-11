import os
import sys
own_dir = os.path.dirname(os.path.realpath(__file__)) 
own_dir =  os.path.realpath(os.path.join(own_dir,".."))
own_dir =  os.path.realpath(os.path.join(own_dir,".."))
sys.path.insert(0, own_dir)
grammars_dir = os.path.join(own_dir,"sabine")
grammars_dir = os.path.join(grammars_dir,"grammars")
samples_dir = os.path.join(own_dir,"samples")

def get_grammar_bundled_grammar_full_path(filename):
  return os.path.join(grammars_dir,filename)

def get_bundled_samples_full_path():
  return os.path.join(samples_dir)

import sabine

