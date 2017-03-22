"""
   This are the BanksGenerator backends
"""
import CBackend

__backends = {
  "cbackend" : {
     "class" : CBackend.CBackend,
     "descr" : """
        This backend is for c language
     """
  }
}

def get_default():
  return CBackend.CBackend

def get_backend(name):
  if __backends.has_key(name):
    return __backends[name]["class"]
  raise ValueError("Backend '%s' not available"%name)


