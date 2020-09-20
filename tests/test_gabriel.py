from context import sabine  # noqa: F401
from context.sabine import GabrielLoader
from sabine.Grammar import Grammar
from sabine.Grammar import PDA


def produce_grammar_and_pda(rule_set, trace=False):
    grammar = Grammar("emtpy_rules", rule_set)
    pda = PDA(grammar, trace_creation=trace)
    return grammar, pda


grammar_1 = """
  create_table_stmt
   : K_A ( K_B | K_C ) ?
   ;

K_A := "A"
K_B := "B"
K_C := "C"
"""

grammar_2 = """
  create_table_stmt
   : ( K_A ( K_B  K_C )? )?
   ;

K_A := "A"
K_B := "B"
K_C := "C"
"""

grammar_3 = """
  parse
    : (create_table_stmt)*
    ;
  create_table_stmt
   : ( K_A ( K_B  K_C )? )?
   ;

K_A := "A"
K_B := "B"
K_C := "C"
"""
grammar_4 = """
parse
 : sql_stmt*
 ;

sql_stmt_list
 : sql_stmt
 ;

sql_stmt
 : (K_EXPLAIN (K_QUERY K_PLAN)?) ? create_table_stmt
 ;

create_table_stmt
   : K_CREATE ( K_TEMP | K_TEMPORARY ) ?
   ;


K_EXPLAIN := #"explain"
K_QUERY := #"query"
K_PLAN := #"plan"
K_CREATE := #"create"
K_TEMP := #"temp"
K_TEMPORARY := #"temporary"

"""

test_sets = [
    [
        grammar_1,
        [
            [["K_A"], True],
            [["K_B"], False],
            [["K_A", "K_B"], True],
            [["K_A", "K_C"], True],
            [["K_A", "K_C", "K_B"], False],
            [["K_A", "K_B", "K_B"], False]
        ]
    ],
    [
        grammar_2,
        [
            [[], True],
            [["K_A", ], True],
            [["K_A", "K_B", "K_C"], True],
        ]
    ],
    [
        grammar_3,
        [
            [[], True],
            [["K_A", ], True],
            [["K_A", "K_B", "K_C"], True],
        ]
    ],
    [
        grammar_4,
        [
            [[], True],
            [["K_CREATE"], True],
            [["K_CREATE", "K_TEMP"], True],
            [["K_CREATE", "K_TEMPORARY"], True],
            [["K_EXPLAIN", "K_CREATE"], True],
            [["K_EXPLAIN", "K_CREATE", "K_TEMP"], True],
            [["K_EXPLAIN", "K_CREATE", "K_TEMPORARY"], True],
            [["K_EXPLAIN", "K_QUERY", "K_PLAN", "K_CREATE"], True],
            [["K_EXPLAIN", "K_QUERY", "K_PLAN", "K_CREATE", "K_TEMP"], True],
            [[
                "K_EXPLAIN", "K_QUERY", "K_PLAN", "K_CREATE", "K_TEMPORARY"
             ], True],
        ]
    ]
]


def assert_grammar_work(grammar_string, input_text, expected):
    parser_data = GabrielLoader.get_parser_data_from_string(grammar_string)
    rules = parser_data["grammar"]
    grammar, pda = produce_grammar_and_pda(rules)
    result, descr = pda.run(input_text, trace_run=False)
    assert result == expected


def help_func_generate():
    for group_n in range(len(test_sets)):
        test_set = test_sets[group_n]
        assert(len(test_set) == 2)
        input_list = test_set[1]
        for input_n in range(len(input_list)):
            print("def test_%d():" % (input_n))
            print(
                "  assert_grammar_work(grammar_%d,"
                " test_sets[%d][1][%d][0], test_sets[%d][1][%d][1])" %
                (group_n + 1, group_n, input_n, group_n, input_n))


def test_1_0():
    assert_grammar_work(
        grammar_1,
        test_sets[0][1][0][0],
        test_sets[0][1][0][1])


def test_1_1():
    assert_grammar_work(
        grammar_1,
        test_sets[0][1][1][0],
        test_sets[0][1][1][1])


def test_1_2():
    assert_grammar_work(
        grammar_1,
        test_sets[0][1][2][0],
        test_sets[0][1][2][1])


def test_1_3():
    assert_grammar_work(
        grammar_1,
        test_sets[0][1][3][0],
        test_sets[0][1][3][1])


def test_1_4():
    assert_grammar_work(
        grammar_1,
        test_sets[0][1][4][0],
        test_sets[0][1][4][1])


def test_1_5():
    assert_grammar_work(
        grammar_1,
        test_sets[0][1][5][0],
        test_sets[0][1][5][1])


def test_2_0():
    assert_grammar_work(
        grammar_2,
        test_sets[1][1][0][0],
        test_sets[1][1][0][1])


def test_2_1():
    assert_grammar_work(
        grammar_2,
        test_sets[1][1][1][0],
        test_sets[1][1][1][1])


def test_2_2():
    assert_grammar_work(
        grammar_2,
        test_sets[1][1][2][0],
        test_sets[1][1][2][1])


def test_3_0():
    assert_grammar_work(
        grammar_3,
        test_sets[2][1][0][0],
        test_sets[2][1][0][1])


def test_3_1():
    assert_grammar_work(
        grammar_3,
        test_sets[2][1][1][0],
        test_sets[2][1][1][1])


def test_3_2():
    assert_grammar_work(
        grammar_3,
        test_sets[2][1][2][0],
        test_sets[2][1][2][1])


def test_4_0():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][0][0],
        test_sets[3][1][0][1])


def test_4_1():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][1][0],
        test_sets[3][1][1][1])


def test_4_2():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][2][0],
        test_sets[3][1][2][1])


def test_4_3():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][3][0],
        test_sets[3][1][3][1])


def test_4_4():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][4][0],
        test_sets[3][1][4][1])


def test_4_5():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][5][0],
        test_sets[3][1][5][1])


def test_4_6():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][6][0],
        test_sets[3][1][6][1])


def test_4_7():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][7][0],
        test_sets[3][1][7][1])


def test_4_8():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][8][0],
        test_sets[3][1][8][1])


def test_4_9():
    assert_grammar_work(
        grammar_4,
        test_sets[3][1][9][0],
        test_sets[3][1][9][1])
