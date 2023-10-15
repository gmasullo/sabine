import os,subprocess,sys,uuid

sys.path.insert(0, os.path.abspath('..'))
sys.path.insert(0, os.path.abspath('.'))


base_path = os.path.abspath('.')
fixtures_path = os.path.join(base_path,"tests","fixtures")

import sabine

def compile_and_link(ppath,sources,output_filename=None,the_env=None):
    if output_filename == None:
        output_filename = os.path.join(str(ppath),"output_%s"%uuid.uuid4())
    args = [ "gcc", "-o", output_filename, "-DSAB_TRACE_TOKENIZER" ] + sources
    output = subprocess.check_output(args,stderr=subprocess.STDOUT,env=the_env)
    return output_filename

def run_executable(exe_name,args,output_redirect = subprocess.STDOUT):
    if type(args) == type(""):
        args = [exe_name, args]
    else:
        args = [exe_name] + args
    return subprocess.check_output(args,stderr=output_redirect)

def assert_executable_succed(exe_name,args):
    return run_executable(exe_name,args)

def assert_executable_fail(exe_name,args):
    succeded = False
    try:
        run_executable(exe_name,args)
    except subprocess.CalledProcessError:
        succeded = False
    assert not succeded





