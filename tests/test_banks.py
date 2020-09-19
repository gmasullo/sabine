from context import sabine
import pytest,uuid,subprocess


def invoke_banks(input_grammar, output_basename):
    output_filename = "output_%s"%uuid.uuid4()
    print(input_grammar)
    print(output_filename)
    sabine_exec = "sabine/BanksGenerator.py"
    output = subprocess.check_output(["python" , sabine_exec, input_grammar, "-o", output_filename],stderr=subprocess.STDOUT)
    print(output)




def test_basic_grammar():
    invoke_banks("grammar_1.sg","basic_grammar")
    assert 0
