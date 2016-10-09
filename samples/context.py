import os
import sys
own_dir = os.path.dirname(os.path.realpath(__file__)) 
own_dir =  os.path.realpath(own_dir + "/../")
sys.path.insert(0, own_dir)
import sabine

