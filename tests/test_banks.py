import uuid
import subprocess
import os

import context


def get_fixture_abspath(fixture_name):
    return os.path.join(context.fixtures_path, fixture_name)


def invoke_banks(tmp_path, input_grammar, output_basename):
    output_filename = os.path.join(str(tmp_path), "output_%s" % uuid.uuid4())
    input_grammar = get_fixture_abspath(input_grammar)

    sabine_exec = "sabine/BanksGenerator.py"
    the_env = os.environ.copy()
    if "PYTHONPATH" in the_env:
        the_env["PYTHONPATH"] = os.path.abspath(
            '.') + ":" + the_env["PYTHONPATH"]
    else:
        the_env["PYTHONPATH"] = os.path.abspath('.')
    subprocess.check_output(
                            [
                                "python",
                                sabine_exec,
                                input_grammar,
                                "-o",
                                output_filename
                             ],
                            stderr=subprocess.STDOUT,  # noqa: E131
                            env=the_env  # noqa: E131
                            )
    return output_filename + ".c"

def test_infix_calculator(tmp_path):
    output_file = invoke_banks(tmp_path, "grammar_simple_calculator.sg", "basic_grammar")
    exe_name = context.compile_and_link(
        tmp_path, [get_fixture_abspath("banks_generic_main.c"), output_file])
    context.assert_executable_succed(
        exe_name, get_fixture_abspath("grammar_simple_calculator-input-1.txt"))

def test_basic_grammar(tmp_path):
    output_file = invoke_banks(tmp_path, "grammar_1.sg", "basic_grammar")
    exe_name = context.compile_and_link(
        tmp_path, [get_fixture_abspath("banks_generic_main.c"), output_file])
    context.assert_executable_succed(
        exe_name, get_fixture_abspath("grammar_1_input_1.txt"))
    context.assert_executable_fail(
        exe_name, get_fixture_abspath("grammar_1_input_2.txt"))

def test_eof_handling(tmp_path):
    output_file = invoke_banks(tmp_path, "grammar_to_test_eof_handling.sg", "basic_grammar")
    exe_name = context.compile_and_link(
        tmp_path, [get_fixture_abspath("banks_generic_main.c"), output_file])
    context.assert_executable_succed(
        exe_name, get_fixture_abspath("input_to_test_eof_handling.txt"))


def test_conflicts_resolution(tmp_path):
    output_file = invoke_banks(tmp_path, "grammar_to_test_conflicts_resolution.sg", "basic_grammar")
    exe_name = context.compile_and_link(
        tmp_path, [output_file])
    output = context.run_executable(exe_name,[])
    assert output == b'1 * 2 = 2\n2 + 5 = 7\nReturned: 0\n'


