from context import sabine   # noqa: F401

from sabine.Grammar import Grammar, PDA
from sabine.GrammarBisonVisitor import GrammarBisonVisitor
import subprocess


grammar_0 = Grammar("very_simple", [
    ["input", ["line"]],
])

grammar_1 = Grammar("grammar_1", [
    ["expr", ["expr", "+", "expr"]],
    ["expr", ["expr", "-", "expr"]],
    ["expr", ["NUM"]],
])


grammar_2 = Grammar("grammar_2", [
    ["expr", ["expr", "+", "addpart"]],
    ["expr", ["expr", "-", "addpart"]],
    ["expr", ["addpart"]],
    ["addpart", ["addpart", "*", "multpart"]],
    ["addpart", ["addpart", "/", "multpart"]],
    ["addpart", ["multpart"]],
    ["multpart", ["group", "^", "multpart"]],
    ["multpart", ["group"]],
    ["group", ["var"]],
    ["group", ["NUM"]],
    ["group", ["(", "expr", ")"]],
    ["var", ["X"]],
    ["var", ["Y"]],
    ["var", ["Z"]],
],
    [
    [Grammar.ASSOC_LEFT, ["+", "-"]]
]
)

grammar_3 = Grammar("grammar_3", [
    ["input", ["line"]],
    ["input", ["input", "line"]],
    ["line", ["exp"]],
    ["exp", ["NUM"]],
    ["exp", ["exp", "+", "exp"]],
    ["exp", ["exp", "-", "exp"]],
    ["exp", ["exp", "*", "exp"]],
    ["exp", ["exp", "/", "exp"]],
    ["exp", ["-", "exp"]],
    ["exp", ["exp", "^", "exp"]],
    ["exp", ["(", "exp", ")"]]
])

grammar_4 = Grammar("sabine", [
    ["input", ["element"]],
    ["input", ["element", "input"]],
    ["element", ["token_def"]],
    ["element", ["production_def"]],
    ["token_def", ["tk_token", "ident"]],
    ["production_def", ["ident", ":", "prod", "other_productions", ";"]],
    ["production_def", ["ident", ":", "prod", ";"]],
    ["other_productions", ["|", "prod"]],
    ["other_productions", ["|", "prod", "other_productions"]],
    ["prod", ["ident"]],
    ["prod", ["ident", "prod"]]
])

grammar_5 = Grammar("grammar_5",
                    [
                        ["production_def", ["ident", "prod_def_head", ";"],
                            "reduce_prod_def_1"],
                        ["production_def", [
                                            "ident",
                                            "prod_def_head",
                                            "prod_def_tail",
                                            ";"
                                           ], "reduce_prod_def_2"],
                        [
                            "prod_def_head",
                            [
                                ':',
                                "el_sequence"
                            ],
                            "reduce_prod_list"
                        ],
                        ["prod_def_tail",
                            [
                                '|',
                                "el_sequence"
                            ], "reduce_prod_list"],
                        ["prod_def_tail",
                            [
                                '|',
                                "el_sequence",
                                "prod_def_tail"
                            ], "reduce_prod_tail"],

                        ["el_sequence", ["ident"], "reduce_el_sequence_1"],
                        ["el_sequence", ["el_sequence", "ident"],
                            "reduce_el_sequence_2"]
                    ])

grammar_6 = Grammar("sabine", [
    ['parse', ['auto_0']],
    ['create_table_stmt', ['auto_1']],
    ['auto_0', [], 'reduce_list_head'],
    ['auto_0', ['auto_0', 'auto_2'], 'reduce_list_tail'],
    ['auto_1', []],
    ['auto_1', ['auto_3']],
    ['auto_2', ['create_table_stmt']],
    ['auto_3', ['K_A', 'auto_4']],
    ['auto_4', []],
    ['auto_4', ['auto_5']],
    ['auto_5', ['K_B', 'K_C']]
])

grammar_7 = Grammar("sabine", [
    ['parse', ['auto_0']],
    ['sql_stmt_list', ['sql_stmt']],
    ['sql_stmt', ['auto_1', 'create_table_stmt']],
    ['create_table_stmt', ['K_CREATE', 'auto_2']],
    ['auto_0', [], 'reduce_list_head'],
    ['auto_0', ['auto_0', 'sql_stmt'], 'reduce_list_tail'],
    ['auto_1', []],
    ['auto_1', ['auto_3']],
    ['auto_2', []],
    ['auto_2', ['auto_4']],
    ['auto_3', ['K_EXPLAIN', 'auto_5']],
    ['auto_4', ['K_TEMP']],
    ['auto_4', ['K_TEMPORARY']],
    ['auto_5', []],
    ['auto_5', ['auto_6']],
    ['auto_6', ['K_QUERY', 'K_PLAN']]
])

grammar_8 = Grammar("sqltoy1", [['parse', ['sql_stmt_list']],
                                ['sql_stmt_list',
                                    ['auto_0', 'sql_stmt', 'auto_1']],
                                ['sql_stmt', ['auto_2', 'auto_3']],
                                ['obj_name', ['any_name', 'auto_4']],
                                ['db_name', ['any_name']],
                                ['col_name', ['any_name']],
                                ['complete_col_name', ['any_name', 'auto_5']],
                                [
                                    'create_table_stmt',
                                    [
                                        'K_CREATE', 'auto_6', 'auto_7',
                                        'obj_name', '(', 'col_def',
                                        'auto_8', ')'
                                    ]
                                ],
                                ['col_def', ['col_name', 'auto_9', 'auto_10']],
                                [
                                    'detach_stmt',
                                    ['K_DETACH', 'auto_11', 'db_name']
                                ],
                                ['drop_stmt', ['K_DROP', 'auto_12',
                                               'auto_13', 'obj_name']],
                                ['vacuum_stmt', ['K_VACUUM']],
                                ['column_def',
                                    ['col_name', 'auto_14', 'auto_15']],
                                ['type_name', ['auto_16', 'auto_17']],
                                ['col_constraint', ['auto_18', 'auto_19']],
                                ['conflict_clause', ['auto_20']],
                                ['literal_value', ['STRING_LITERAL']],
                                ['bind_parameter', ['obj_name']],
                                ['expr', ['term']],
                                ['expr', ['(', 'expr', ')']],
                                ['expr', ['expr', 'tk_5', 'expr']],
                                ['expr', ['expr', '/', 'expr']],
                                ['expr', ['expr', '*', 'expr']],
                                ['expr', ['expr', '%', 'expr']],
                                ['expr', ['expr', '+', 'expr']],
                                ['expr', ['expr', '-', 'expr']],
                                ['expr', ['expr', 'tk_11', 'expr']],
                                ['expr', ['expr', 'tk_12', 'expr']],
                                ['expr', ['expr', '&', 'expr']],
                                ['expr', ['expr', '|', 'expr']],
                                ['expr', ['expr', '<', 'expr']],
                                ['expr', ['expr', 'tk_16', 'expr']],
                                ['expr', ['expr', '>', 'expr']],
                                ['expr', ['expr', 'tk_18', 'expr']],
                                ['expr', ['expr', '=', 'expr']],
                                ['expr', ['expr', 'tk_20', 'expr']],
                                ['expr', ['expr', 'tk_21', 'expr']],
                                ['expr', ['expr', 'tk_22', 'expr']],
                                ['expr', ['IDENTIFIER']],
                                ['expr', ['K_JOIN']],
                                ['nm', ['IDENTIFIER']],
                                ['nm', ['STRING_LITERAL']],
                                ['term', ['K_NULL']],
                                ['foreign_key_clause',
                                 ['K_REFERENCES',
                                  'foreign_table',
                                  'auto_21',
                                  'auto_22',
                                  'auto_23']],
                                ['raise_function', [
                                    'K_RAISE', '(', 'auto_24', ')']],
                                ['pragma_value', ['signed_number']],
                                ['pragma_value', ['name']],
                                ['pragma_value', ['STRING_LITERAL']],
                                [
                                        'signed_number',
                                        ['auto_25', 'NUMERIC_LITERAL']
                                ],
                                ['literal_value', ['NUMERIC_LITERAL']],
                                ['literal_value', ['STRING_LITERAL']],
                                ['literal_value', ['K_NULL']],
                                ['literal_value', ['K_CURRENT_TIME']],
                                ['literal_value', ['K_CURRENT_DATE']],
                                ['literal_value', ['K_CURRENT_TIMESTAMP']],
                                ['unary_operator', ['-']],
                                ['unary_operator', ['+']],
                                ['unary_operator', ['~']],
                                ['unary_operator', ['K_NOT']],
                                ['error_message', ['STRING_LITERAL']],
                                ['keyword', ['K_ABORT']],
                                ['keyword', ['K_ACTION']],
                                ['keyword', ['K_ADD']],
                                ['keyword', ['K_AFTER']],
                                ['keyword', ['K_ALL']],
                                ['keyword', ['K_ALTER']],
                                ['keyword', ['K_ANALYZE']],
                                ['keyword', ['K_AND']],
                                ['keyword', ['K_AS']],
                                ['keyword', ['K_ASC']],
                                ['keyword', ['K_ATTACH']],
                                ['keyword', ['K_AUTOINCREMENT']],
                                ['keyword', ['K_BEFORE']],
                                ['keyword', ['K_BEGIN']],
                                ['keyword', ['K_BETWEEN']],
                                ['keyword', ['K_BY']],
                                ['keyword', ['K_CASCADE']],
                                ['keyword', ['K_CASE']],
                                ['keyword', ['K_CAST']],
                                ['keyword', ['K_CHECK']],
                                ['keyword', ['K_COLLATE']],
                                ['keyword', ['K_COLUMN']],
                                ['keyword', ['K_COMMIT']],
                                ['keyword', ['K_CONFLICT']],
                                ['keyword', ['K_CONSTRAINT']],
                                ['keyword', ['K_CREATE']],
                                ['keyword', ['K_CROSS']],
                                ['keyword', ['K_CURRENT_DATE']],
                                ['keyword', ['K_CURRENT_TIME']],
                                ['keyword', ['K_CURRENT_TIMESTAMP']],
                                ['keyword', ['K_DATABASE']],
                                ['keyword', ['K_DEFAULT']],
                                ['keyword', ['K_DEFERRABLE']],
                                ['keyword', ['K_DEFERRED']],
                                ['keyword', ['K_DELETE']],
                                ['keyword', ['K_DESC']],
                                ['keyword', ['K_DETACH']],
                                ['keyword', ['K_DISTINCT']],
                                ['keyword', ['K_DROP']],
                                ['keyword', ['K_EACH']],
                                ['keyword', ['K_ELSE']],
                                ['keyword', ['K_END']],
                                ['keyword', ['K_ESCAPE']],
                                ['keyword', ['K_EXCEPT']],
                                ['keyword', ['K_EXCLUSIVE']],
                                ['keyword', ['K_EXISTS']],
                                ['keyword', ['K_EXPLAIN']],
                                ['keyword', ['K_FAIL']],
                                ['keyword', ['K_FOR']],
                                ['keyword', ['K_FOREIGN']],
                                ['keyword', ['K_FROM']],
                                ['keyword', ['K_FULL']],
                                ['keyword', ['K_GLOB']],
                                ['keyword', ['K_GROUP']],
                                ['keyword', ['K_HAVING']],
                                ['keyword', ['K_IF']],
                                ['keyword', ['K_IGNORE']],
                                ['keyword', ['K_IMMEDIATE']],
                                ['keyword', ['K_IN']],
                                ['keyword', ['K_INDEX']],
                                ['keyword', ['K_INDEXED']],
                                ['keyword', ['K_INITIALLY']],
                                ['keyword', ['K_INNER']],
                                ['keyword', ['K_INSERT']],
                                ['keyword', ['K_INSTEAD']],
                                ['keyword', ['K_INTERSECT']],
                                ['keyword', ['K_INTO']],
                                ['keyword', ['K_IS']],
                                ['keyword', ['K_ISNULL']],
                                ['keyword', ['K_JOIN']],
                                ['keyword', ['K_KEY']],
                                ['keyword', ['K_LEFT']],
                                ['keyword', ['K_LIKE']],
                                ['keyword', ['K_LIMIT']],
                                ['keyword', ['K_MATCH']],
                                ['keyword', ['K_NATURAL']],
                                ['keyword', ['K_NO']],
                                ['keyword', ['K_NOT']],
                                ['keyword', ['K_NOTNULL']],
                                ['keyword', ['K_NULL']],
                                ['keyword', ['K_OF']],
                                ['keyword', ['K_OFFSET']],
                                ['keyword', ['K_ON']],
                                ['keyword', ['K_OR']],
                                ['keyword', ['K_ORDER']],
                                ['keyword', ['K_OUTER']],
                                ['keyword', ['K_PLAN']],
                                ['keyword', ['K_PRAGMA']],
                                ['keyword', ['K_PRIMARY']],
                                ['keyword', ['K_QUERY']],
                                ['keyword', ['K_RAISE']],
                                ['keyword', ['K_RECURSIVE']],
                                ['keyword', ['K_REFERENCES']],
                                ['keyword', ['K_REGEXP']],
                                ['keyword', ['K_REINDEX']],
                                ['keyword', ['K_RELEASE']],
                                ['keyword', ['K_RENAME']],
                                ['keyword', ['K_REPLACE']],
                                ['keyword', ['K_RESTRICT']],
                                ['keyword', ['K_RIGHT']],
                                ['keyword', ['K_ROLLBACK']],
                                ['keyword', ['K_ROW']],
                                ['keyword', ['K_SAVEPOINT']],
                                ['keyword', ['K_SELECT']],
                                ['keyword', ['K_SET']],
                                ['keyword', ['K_TABLE']],
                                ['keyword', ['K_TEMP']],
                                ['keyword', ['K_TEMPORARY']],
                                ['keyword', ['K_THEN']],
                                ['keyword', ['K_TO']],
                                ['keyword', ['K_TRANSACTION']],
                                ['keyword', ['K_TRIGGER']],
                                ['keyword', ['K_UNION']],
                                ['keyword', ['K_UNIQUE']],
                                ['keyword', ['K_UPDATE']],
                                ['keyword', ['K_USING']],
                                ['keyword', ['K_VACUUM']],
                                ['keyword', ['K_VALUES']],
                                ['keyword', ['K_VIEW']],
                                ['keyword', ['K_VIRTUAL']],
                                ['keyword', ['K_WHEN']],
                                ['keyword', ['K_WHERE']],
                                ['keyword', ['K_WITH']],
                                ['keyword', ['K_WITHOUT']],
                                ['name', ['any_name']],
                                ['function_name', ['any_name']],
                                ['database_name', ['any_name']],
                                ['table_name', ['any_name']],
                                ['column_name', ['any_name']],
                                ['collation_name', ['any_name']],
                                ['foreign_table', ['any_name']],
                                ['index_name', ['any_name']],
                                ['trigger_name', ['any_name']],
                                ['view_name', ['any_name']],
                                ['pragma_name', ['any_name']],
                                ['savepoint_name', ['any_name']],
                                ['transaction_name', ['any_name']],
                                ['any_name', ['IDENTIFIER']],
                                ['any_name', ['STRING_LITERAL']],
                                ['BLOB_LITERAL', ['X', 'STRING_LITERAL']],
                                ['auto_0', [], 'reduce_list_head'],
                                [
                                        'auto_0',
                                        ['auto_0', ';'], 'reduce_list_tail'],
                                ['auto_1', [], 'reduce_list_head'],
                                ['auto_1', ['auto_1', 'auto_26'],
                                    'reduce_list_tail'],
                                ['auto_2', []],
                                ['auto_2', ['auto_27']],
                                ['auto_4', []],
                                ['auto_4', ['auto_28']],
                                ['auto_5', [], 'reduce_list_head'],
                                ['auto_5', ['auto_5', 'auto_29'],
                                    'reduce_list_tail'],
                                ['auto_7', []],
                                ['auto_7', ['auto_30']],
                                ['auto_8', [], 'reduce_list_head'],
                                ['auto_8', ['auto_8', 'auto_31'],
                                    'reduce_list_tail'],
                                ['auto_9', []],
                                ['auto_9', ['type_name']],
                                ['auto_10', [], 'reduce_list_head'],
                                ['auto_10', ['auto_10', 'col_constraint'],
                                    'reduce_list_tail'],
                                ['auto_11', []],
                                ['auto_11', ['K_DATABASE']],
                                ['auto_13', []],
                                ['auto_13', ['auto_32']],
                                ['auto_14', []],
                                ['auto_14', ['type_name']],
                                ['auto_15', [], 'reduce_list_head'],
                                ['auto_15', ['auto_15', 'col_constraint'],
                                    'reduce_list_tail'],
                                ['auto_16', ['name']],
                                ['auto_16', ['auto_16', 'name']],
                                ['auto_17', []],
                                ['auto_17', ['auto_33']],
                                ['auto_18', []],
                                ['auto_18', ['auto_34']],
                                ['auto_20', []],
                                ['auto_20', ['auto_35']],
                                ['auto_21', []],
                                ['auto_21', ['auto_36']],
                                ['auto_22', [], 'reduce_list_head'],
                                ['auto_22', ['auto_22', 'auto_37'],
                                    'reduce_list_tail'],
                                ['auto_23', []],
                                ['auto_23', ['auto_38']],
                                ['auto_25', []],
                                ['auto_25', ['auto_39']],
                                ['auto_3', ['create_table_stmt']],
                                ['auto_3', ['detach_stmt']],
                                ['auto_3', ['drop_stmt']],
                                ['auto_6', ['K_TABLE']],
                                ['auto_6', ['K_VIEW']],
                                ['auto_12', ['K_INDEX']],
                                ['auto_12', ['K_TABLE']],
                                ['auto_12', ['K_TRIGGER']],
                                ['auto_12', ['K_VIEW']],
                                ['auto_19', ['K_PRIMARY', 'K_KEY', 'auto_40',
                                             'conflict_clause', 'auto_41']],
                                [
                                        'auto_19',
                                        [
                                            'auto_42',
                                            'K_NULL',
                                            'conflict_clause'
                                        ]
                                ],
                                ['auto_19', ['K_UNIQUE', 'conflict_clause']],
                                ['auto_19', ['K_CHECK', '(', 'expr', ')']],
                                ['auto_19', ['K_COLLATE', 'collation_name']],
                                ['auto_19', ['foreign_key_clause']],
                                ['auto_24', ['K_IGNORE']],
                                ['auto_24', ['auto_43', ',', 'error_message']],
                                ['auto_26', ['auto_44', 'sql_stmt']],
                                ['auto_27', ['K_EXPLAIN', 'auto_45']],
                                ['auto_28', ['.', 'any_name']],
                                ['auto_29', ['.', 'any_name']],
                                ['auto_30', ['K_IF', 'K_NOT', 'K_EXISTS']],
                                ['auto_31', [',', 'col_def']],
                                ['auto_32', ['K_IF', 'K_EXISTS']],
                                ['auto_33', ['(', 'signed_number', ')']],
                                [
                                        'auto_33',
                                        [
                                                '(',
                                                'signed_number',
                                                ',',
                                                'signed_number',
                                                ')'
                                         ]
                                ],
                                ['auto_34', ['K_CONSTRAINT', 'name']],
                                ['auto_40', []],
                                ['auto_40', ['auto_46']],
                                ['auto_41', []],
                                ['auto_41', ['K_AUTOINCREMENT']],
                                ['auto_42', []],
                                ['auto_42', ['K_NOT']],
                                ['auto_35', ['K_ON', 'K_CONFLICT', 'auto_47']],
                                ['auto_36', [
                                    '(', 'column_name', 'auto_48', ')']],
                                ['auto_37', ['auto_49']],
                                [
                                        'auto_38',
                                        ['auto_50', 'K_DEFERRABLE', 'auto_51']
                                ],
                                ['auto_39', ['+']],
                                ['auto_39', ['-']],
                                ['auto_43', ['K_ROLLBACK']],
                                ['auto_43', ['K_ABORT']],
                                ['auto_43', ['K_FAIL']],
                                ['auto_44', [';']],
                                ['auto_44', ['auto_44', ';']],
                                ['auto_45', []],
                                ['auto_45', ['auto_52']],
                                ['auto_48', [], 'reduce_list_head'],
                                ['auto_48', ['auto_48', 'auto_53'],
                                    'reduce_list_tail'],
                                ['auto_50', []],
                                ['auto_50', ['K_NOT']],
                                ['auto_51', []],
                                ['auto_51', ['auto_54']],
                                ['auto_46', ['K_ASC']],
                                ['auto_46', ['K_DESC']],
                                ['auto_47', ['K_ROLLBACK']],
                                ['auto_47', ['K_ABORT']],
                                ['auto_47', ['K_FAIL']],
                                ['auto_47', ['K_IGNORE']],
                                ['auto_47', ['K_REPLACE']],
                                ['auto_49', ['K_ON', 'auto_55', 'auto_56']],
                                ['auto_49', ['K_MATCH', 'name']],
                                ['auto_52', ['K_QUERY', 'K_PLAN']],
                                ['auto_53', [',', 'column_name']],
                                ['auto_54', ['K_INITIALLY', 'K_DEFERRED']],
                                ['auto_54', ['K_INITIALLY', 'K_IMMEDIATE']],
                                ['auto_55', ['K_DELETE']],
                                ['auto_55', ['K_UPDATE']],
                                ['auto_56', ['K_SET', 'K_NULL']],
                                ['auto_56', ['K_SET', 'K_DEFAULT']],
                                ['auto_56', ['K_CASCADE']],
                                ['auto_56', ['K_RESTRICT']],
                                ['auto_56', ['K_NO', 'K_ACTION']]])

grammar_9 = Grammar("sqltoy 2", [['parse', ['sql_stmt_list']],
                                 [
                                     'sql_stmt_list',
                                     [
                                        'auto_0',
                                        'sql_stmt',
                                        'auto_1',
                                        'auto_2'
                                     ]
                                 ],
                                 ['sql_stmt', ['auto_3', 'auto_4']],
                                 ['obj_name', ['any_name', 'auto_5']],
                                 ['db_name', ['any_name']],
                                 ['col_name', ['any_name']],
                                 ['complete_col_name', ['any_name', 'auto_6']],
                                 [
                                     'create_table_stmt',
                                     [
                                         'K_CREATE', 'auto_7', 'auto_8',
                                         'obj_name', '(', 'col_def',
                                         'auto_9', ')'
                                     ]
                                 ],
                                 [
                                     'col_def',
                                     ['col_name', 'auto_10', 'auto_11']
                                 ],
                                 [
                                     'detach_stmt',
                                     ['K_DETACH', 'auto_12', 'db_name']
                                 ],
                                 ['drop_stmt', ['K_DROP', 'auto_13',
                                                'auto_14', 'obj_name']],
                                 ['vacuum_stmt', ['K_VACUUM']],
                                 [
                                     'column_def',
                                     ['col_name', 'auto_15', 'auto_16']
                                 ],
                                 ['type_name', ['auto_17', 'auto_18']],
                                 ['col_constraint', ['auto_19', 'auto_20']],
                                 ['conflict_clause', ['auto_21']],
                                 ['literal_value', ['STRING_LITERAL']],
                                 ['bind_parameter', ['obj_name']],
                                 ['expr', ['term']],
                                 ['expr', ['(', 'expr', ')']],
                                 ['expr', ['expr', 'tk_5', 'expr']],
                                 ['expr', ['expr', '/', 'expr']],
                                 ['expr', ['expr', '*', 'expr']],
                                 ['expr', ['expr', '%', 'expr']],
                                 ['expr', ['expr', '+', 'expr']],
                                 ['expr', ['expr', '-', 'expr']],
                                 ['expr', ['expr', 'tk_11', 'expr']],
                                 ['expr', ['expr', 'tk_12', 'expr']],
                                 ['expr', ['expr', '&', 'expr']],
                                 ['expr', ['expr', '|', 'expr']],
                                 ['expr', ['expr', '<', 'expr']],
                                 ['expr', ['expr', 'tk_16', 'expr']],
                                 ['expr', ['expr', '>', 'expr']],
                                 ['expr', ['expr', 'tk_18', 'expr']],
                                 ['expr', ['expr', '=', 'expr']],
                                 ['expr', ['expr', 'tk_20', 'expr']],
                                 ['expr', ['expr', 'tk_21', 'expr']],
                                 ['expr', ['expr', 'tk_22', 'expr']],
                                 ['expr', ['IDENTIFIER']],
                                 ['expr', ['K_JOIN']],
                                 ['nm', ['IDENTIFIER']],
                                 ['nm', ['STRING_LITERAL']],
                                 ['term', ['K_NULL']],
                                 ['foreign_key_clause',
                                  ['K_REFERENCES',
                                   'foreign_table',
                                   'auto_22',
                                   'auto_23',
                                   'auto_24']],
                                 ['raise_function', [
                                     'K_RAISE', '(', 'auto_25', ')']],
                                 ['pragma_value', ['signed_number']],
                                 ['pragma_value', ['name']],
                                 ['pragma_value', ['STRING_LITERAL']],
                                 [
                                         'signed_number',
                                         ['auto_26', 'NUMERIC_LITERAL']
                                 ],
                                 ['literal_value', ['NUMERIC_LITERAL']],
                                 ['literal_value', ['STRING_LITERAL']],
                                 ['literal_value', ['K_NULL']],
                                 ['literal_value', ['K_CURRENT_TIME']],
                                 ['literal_value', ['K_CURRENT_DATE']],
                                 ['literal_value', ['K_CURRENT_TIMESTAMP']],
                                 ['unary_operator', ['-']],
                                 ['unary_operator', ['+']],
                                 ['unary_operator', ['~']],
                                 ['unary_operator', ['K_NOT']],
                                 ['error_message', ['STRING_LITERAL']],
                                 ['keyword', ['K_ABORT']],
                                 ['keyword', ['K_ACTION']],
                                 ['keyword', ['K_ADD']],
                                 ['keyword', ['K_AFTER']],
                                 ['keyword', ['K_ALL']],
                                 ['keyword', ['K_ALTER']],
                                 ['keyword', ['K_ANALYZE']],
                                 ['keyword', ['K_AND']],
                                 ['keyword', ['K_AS']],
                                 ['keyword', ['K_ASC']],
                                 ['keyword', ['K_ATTACH']],
                                 ['keyword', ['K_AUTOINCREMENT']],
                                 ['keyword', ['K_BEFORE']],
                                 ['keyword', ['K_BEGIN']],
                                 ['keyword', ['K_BETWEEN']],
                                 ['keyword', ['K_BY']],
                                 ['keyword', ['K_CASCADE']],
                                 ['keyword', ['K_CASE']],
                                 ['keyword', ['K_CAST']],
                                 ['keyword', ['K_CHECK']],
                                 ['keyword', ['K_COLLATE']],
                                 ['keyword', ['K_COLUMN']],
                                 ['keyword', ['K_COMMIT']],
                                 ['keyword', ['K_CONFLICT']],
                                 ['keyword', ['K_CONSTRAINT']],
                                 ['keyword', ['K_CREATE']],
                                 ['keyword', ['K_CROSS']],
                                 ['keyword', ['K_CURRENT_DATE']],
                                 ['keyword', ['K_CURRENT_TIME']],
                                 ['keyword', ['K_CURRENT_TIMESTAMP']],
                                 ['keyword', ['K_DATABASE']],
                                 ['keyword', ['K_DEFAULT']],
                                 ['keyword', ['K_DEFERRABLE']],
                                 ['keyword', ['K_DEFERRED']],
                                 ['keyword', ['K_DELETE']],
                                 ['keyword', ['K_DESC']],
                                 ['keyword', ['K_DETACH']],
                                 ['keyword', ['K_DISTINCT']],
                                 ['keyword', ['K_DROP']],
                                 ['keyword', ['K_EACH']],
                                 ['keyword', ['K_ELSE']],
                                 ['keyword', ['K_END']],
                                 ['keyword', ['K_ESCAPE']],
                                 ['keyword', ['K_EXCEPT']],
                                 ['keyword', ['K_EXCLUSIVE']],
                                 ['keyword', ['K_EXISTS']],
                                 ['keyword', ['K_EXPLAIN']],
                                 ['keyword', ['K_FAIL']],
                                 ['keyword', ['K_FOR']],
                                 ['keyword', ['K_FOREIGN']],
                                 ['keyword', ['K_FROM']],
                                 ['keyword', ['K_FULL']],
                                 ['keyword', ['K_GLOB']],
                                 ['keyword', ['K_GROUP']],
                                 ['keyword', ['K_HAVING']],
                                 ['keyword', ['K_IF']],
                                 ['keyword', ['K_IGNORE']],
                                 ['keyword', ['K_IMMEDIATE']],
                                 ['keyword', ['K_IN']],
                                 ['keyword', ['K_INDEX']],
                                 ['keyword', ['K_INDEXED']],
                                 ['keyword', ['K_INITIALLY']],
                                 ['keyword', ['K_INNER']],
                                 ['keyword', ['K_INSERT']],
                                 ['keyword', ['K_INSTEAD']],
                                 ['keyword', ['K_INTERSECT']],
                                 ['keyword', ['K_INTO']],
                                 ['keyword', ['K_IS']],
                                 ['keyword', ['K_ISNULL']],
                                 ['keyword', ['K_JOIN']],
                                 ['keyword', ['K_KEY']],
                                 ['keyword', ['K_LEFT']],
                                 ['keyword', ['K_LIKE']],
                                 ['keyword', ['K_LIMIT']],
                                 ['keyword', ['K_MATCH']],
                                 ['keyword', ['K_NATURAL']],
                                 ['keyword', ['K_NO']],
                                 ['keyword', ['K_NOT']],
                                 ['keyword', ['K_NOTNULL']],
                                 ['keyword', ['K_NULL']],
                                 ['keyword', ['K_OF']],
                                 ['keyword', ['K_OFFSET']],
                                 ['keyword', ['K_ON']],
                                 ['keyword', ['K_OR']],
                                 ['keyword', ['K_ORDER']],
                                 ['keyword', ['K_OUTER']],
                                 ['keyword', ['K_PLAN']],
                                 ['keyword', ['K_PRAGMA']],
                                 ['keyword', ['K_PRIMARY']],
                                 ['keyword', ['K_QUERY']],
                                 ['keyword', ['K_RAISE']],
                                 ['keyword', ['K_RECURSIVE']],
                                 ['keyword', ['K_REFERENCES']],
                                 ['keyword', ['K_REGEXP']],
                                 ['keyword', ['K_REINDEX']],
                                 ['keyword', ['K_RELEASE']],
                                 ['keyword', ['K_RENAME']],
                                 ['keyword', ['K_REPLACE']],
                                 ['keyword', ['K_RESTRICT']],
                                 ['keyword', ['K_RIGHT']],
                                 ['keyword', ['K_ROLLBACK']],
                                 ['keyword', ['K_ROW']],
                                 ['keyword', ['K_SAVEPOINT']],
                                 ['keyword', ['K_SELECT']],
                                 ['keyword', ['K_SET']],
                                 ['keyword', ['K_TABLE']],
                                 ['keyword', ['K_TEMP']],
                                 ['keyword', ['K_TEMPORARY']],
                                 ['keyword', ['K_THEN']],
                                 ['keyword', ['K_TO']],
                                 ['keyword', ['K_TRANSACTION']],
                                 ['keyword', ['K_TRIGGER']],
                                 ['keyword', ['K_UNION']],
                                 ['keyword', ['K_UNIQUE']],
                                 ['keyword', ['K_UPDATE']],
                                 ['keyword', ['K_USING']],
                                 ['keyword', ['K_VACUUM']],
                                 ['keyword', ['K_VALUES']],
                                 ['keyword', ['K_VIEW']],
                                 ['keyword', ['K_VIRTUAL']],
                                 ['keyword', ['K_WHEN']],
                                 ['keyword', ['K_WHERE']],
                                 ['keyword', ['K_WITH']],
                                 ['keyword', ['K_WITHOUT']],
                                 ['name', ['any_name']],
                                 ['function_name', ['any_name']],
                                 ['database_name', ['any_name']],
                                 ['table_name', ['any_name']],
                                 ['column_name', ['any_name']],
                                 ['collation_name', ['any_name']],
                                 ['foreign_table', ['any_name']],
                                 ['index_name', ['any_name']],
                                 ['trigger_name', ['any_name']],
                                 ['view_name', ['any_name']],
                                 ['pragma_name', ['any_name']],
                                 ['savepoint_name', ['any_name']],
                                 ['transaction_name', ['any_name']],
                                 ['any_name', ['IDENTIFIER']],
                                 ['any_name', ['STRING_LITERAL']],
                                 ['BLOB_LITERAL', ['X', 'STRING_LITERAL']],
                                 ['auto_0', [], 'reduce_list_head'],
                                 [
                                         'auto_0',
                                         ['auto_0', ';'],
                                         'reduce_list_tail'
                                 ],
                                 ['auto_1', [], 'reduce_list_head'],
                                 ['auto_1', ['auto_1', 'auto_27'],
                                     'reduce_list_tail'],
                                 ['auto_2', [], 'reduce_list_head'],
                                 [
                                         'auto_2',
                                         ['auto_2', ';'],
                                         'reduce_list_tail'
                                 ],
                                 ['auto_3', []],
                                 ['auto_3', ['auto_28']],
                                 ['auto_5', []],
                                 ['auto_5', ['auto_29']],
                                 ['auto_6', [], 'reduce_list_head'],
                                 ['auto_6', ['auto_6', 'auto_30'],
                                     'reduce_list_tail'],
                                 ['auto_8', []],
                                 ['auto_8', ['auto_31']],
                                 ['auto_9', [], 'reduce_list_head'],
                                 ['auto_9', ['auto_9', 'auto_32'],
                                     'reduce_list_tail'],
                                 ['auto_10', []],
                                 ['auto_10', ['type_name']],
                                 ['auto_11', [], 'reduce_list_head'],
                                 ['auto_11', ['auto_11', 'col_constraint'],
                                     'reduce_list_tail'],
                                 ['auto_12', []],
                                 ['auto_12', ['K_DATABASE']],
                                 ['auto_14', []],
                                 ['auto_14', ['auto_33']],
                                 ['auto_15', []],
                                 ['auto_15', ['type_name']],
                                 ['auto_16', [], 'reduce_list_head'],
                                 ['auto_16', ['auto_16', 'col_constraint'],
                                     'reduce_list_tail'],
                                 ['auto_17', ['name']],
                                 ['auto_17', ['auto_17', 'name']],
                                 ['auto_18', []],
                                 ['auto_18', ['auto_34']],
                                 ['auto_19', []],
                                 ['auto_19', ['auto_35']],
                                 ['auto_21', []],
                                 ['auto_21', ['auto_36']],
                                 ['auto_22', []],
                                 ['auto_22', ['auto_37']],
                                 ['auto_23', [], 'reduce_list_head'],
                                 ['auto_23', ['auto_23', 'auto_38'],
                                     'reduce_list_tail'],
                                 ['auto_24', []],
                                 ['auto_24', ['auto_39']],
                                 ['auto_26', []],
                                 ['auto_26', ['auto_40']],
                                 ['auto_4', ['create_table_stmt']],
                                 ['auto_4', ['detach_stmt']],
                                 ['auto_4', ['drop_stmt']],
                                 ['auto_7', ['K_TABLE']],
                                 ['auto_7', ['K_VIEW']],
                                 ['auto_13', ['K_INDEX']],
                                 ['auto_13', ['K_TABLE']],
                                 ['auto_13', ['K_TRIGGER']],
                                 ['auto_13', ['K_VIEW']],
                                 ['auto_20', ['K_PRIMARY', 'K_KEY', 'auto_41',
                                              'conflict_clause', 'auto_42']],
                                 [
                                     'auto_20',
                                     ['auto_43', 'K_NULL', 'conflict_clause']
                                 ],
                                 ['auto_20', ['K_UNIQUE', 'conflict_clause']],
                                 ['auto_20', ['K_CHECK', '(', 'expr', ')']],
                                 ['auto_20', ['K_COLLATE', 'collation_name']],
                                 ['auto_20', ['foreign_key_clause']],
                                 ['auto_25', ['K_IGNORE']],
                                 [
                                     'auto_25',
                                     ['auto_44', ',', 'error_message']
                                 ],
                                 ['auto_27', ['auto_45', 'sql_stmt']],
                                 ['auto_28', ['K_EXPLAIN', 'auto_46']],
                                 ['auto_29', ['.', 'any_name']],
                                 ['auto_30', ['.', 'any_name']],
                                 ['auto_31', ['K_IF', 'K_NOT', 'K_EXISTS']],
                                 ['auto_32', [',', 'col_def']],
                                 ['auto_33', ['K_IF', 'K_EXISTS']],
                                 ['auto_34', ['(', 'signed_number', ')']],
                                 [
                                         'auto_34',
                                         [
                                             '(', 'signed_number', ',',
                                             'signed_number', ')'
                                         ]
                                 ],
                                 ['auto_35', ['K_CONSTRAINT', 'name']],
                                 ['auto_41', []],
                                 ['auto_41', ['auto_47']],
                                 ['auto_42', []],
                                 ['auto_42', ['K_AUTOINCREMENT']],
                                 ['auto_43', []],
                                 ['auto_43', ['K_NOT']],
                                 ['auto_36',
                                  ['K_ON', 'K_CONFLICT', 'auto_48']],
                                 ['auto_37', [
                                     '(', 'column_name', 'auto_49', ')']],
                                 ['auto_38', ['auto_50']],
                                 ['auto_39',
                                  ['auto_51', 'K_DEFERRABLE', 'auto_52']],
                                 ['auto_40', ['+']],
                                 ['auto_40', ['-']],
                                 ['auto_44', ['K_ROLLBACK']],
                                 ['auto_44', ['K_ABORT']],
                                 ['auto_44', ['K_FAIL']],
                                 ['auto_45', [';']],
                                 ['auto_45', ['auto_45', ';']],
                                 ['auto_46', []],
                                 ['auto_46', ['auto_53']],
                                 ['auto_49', [], 'reduce_list_head'],
                                 ['auto_49', ['auto_49', 'auto_54'],
                                     'reduce_list_tail'],
                                 ['auto_51', []],
                                 ['auto_51', ['K_NOT']],
                                 ['auto_52', []],
                                 ['auto_52', ['auto_55']],
                                 ['auto_47', ['K_ASC']],
                                 ['auto_47', ['K_DESC']],
                                 ['auto_48', ['K_ROLLBACK']],
                                 ['auto_48', ['K_ABORT']],
                                 ['auto_48', ['K_FAIL']],
                                 ['auto_48', ['K_IGNORE']],
                                 ['auto_48', ['K_REPLACE']],
                                 ['auto_50', ['K_ON', 'auto_56', 'auto_57']],
                                 ['auto_50', ['K_MATCH', 'name']],
                                 ['auto_53', ['K_QUERY', 'K_PLAN']],
                                 ['auto_54', [',', 'column_name']],
                                 ['auto_55', ['K_INITIALLY', 'K_DEFERRED']],
                                 ['auto_55', ['K_INITIALLY', 'K_IMMEDIATE']],
                                 ['auto_56', ['K_DELETE']],
                                 ['auto_56', ['K_UPDATE']],
                                 ['auto_57', ['K_SET', 'K_NULL']],
                                 ['auto_57', ['K_SET', 'K_DEFAULT']],
                                 ['auto_57', ['K_CASCADE']],
                                 ['auto_57', ['K_RESTRICT']],
                                 ['auto_57', ['K_NO', 'K_ACTION']]])


def verify_grammar_against_bison(test_name,
                                 grammar,
                                 inputs,
                                 accept_expected,
                                 number_of_conflicts=0,
                                 delete_outputs=True):

    # print "Running bison test '%s'..."%test_name,

    for inp in inputs:
        if inp not in grammar.terminals:
            ret = [
                False,
                "Bad parameters passed: input '%s' is not a terminal" %
                inp]
            return ret

    bsource = "/tmp/prova.y"
    csource = "/tmp/prova.tab.c"
    boutput = "/tmp/prova.output"

    precode = """
    #define YYDEBUG 1
    // this is the precode
    void yyerror (char const *s);
    int yylex();

    static int tokens[] = {
    """
    for i in inputs:
        if len(i) == 1:
            precode = precode + "'%s', " % i
        else:
            precode = precode + "%s, " % i

    precode = precode + "\n};\n"
    precode = precode + \
        "static int tokens_count = sizeof(tokens)/sizeof(tokens[0]);\n"

    postcode = """
    // this is the postcode
    void
    yyerror (char const *s)
    {
    //    fprintf (stderr, "%s\\n", s);
    }
    int yylex() {
    static int cnt = 0;
    if(cnt >= tokens_count)
      return 0;
    return tokens[cnt++];
    }
    int main()
    {
    int ret;
    yydebug = 1;
    ret = yyparse();
    if(ret == 0)
      fprintf(stderr,"Accepted\\n");
    else
      fprintf(stderr,"Rejected\\n");
    return ret;
    }
    """

    generator = GrammarBisonVisitor(bsource, precode, postcode)
    grammar.visit(generator)

    subprocess.check_output(
        ["bison", "-v", bsource, "-o", csource], stderr=subprocess.STDOUT)

    p1 = subprocess.Popen(["grep", "^State", boutput, ],
                          stdout=subprocess.PIPE)
    p2 = subprocess.Popen(["grep", "-v", "confli"],
                          stdin=p1.stdout, stdout=subprocess.PIPE)
    p3 = subprocess.Popen(["wc", "-l"], stdin=p2.stdout,
                          stdout=subprocess.PIPE)
    p1.wait()
    p1.stdout.close()  # Allow p1 to receive a SIGPIPE if p2 exits.
    n_bison_state = int(p3.communicate()[0])

    if delete_outputs:
        subprocess.call(["rm", csource])

    pda = PDA(grammar)

    # sabine is always creating a PDA one less
    # state on accept.
    if pda.get_n_states() + 1 != n_bison_state:
        ret = [
            False, "bison created %d states, "
            "sabine created %d (have a look to '%s')" %
            (n_bison_state, pda.get_n_states(), boutput)]
    else:
        ret = [True, "success"]

    assert pda.get_n_states() + 1 == n_bison_state

    if delete_outputs:
        subprocess.call(["rm", bsource])
        subprocess.call(["rm", boutput])


def verify_grammar(test_name,
                   grammar,
                   inputs,
                   accept_expected,
                   number_of_conflicts=0):
    pda = PDA(grammar)
    conflicts = pda.get_conflicts()
    assert len(conflicts) == number_of_conflicts
    result = pda.run(inputs)
    assert result[0] == accept_expected


def test_1():
    verify_grammar_against_bison("test 1", grammar_2, ["NUM", "+", "X"], True)


def test_2():
    verify_grammar_against_bison(
        "test 2", grammar_2, [
            "NUM", "+", "+", "X"], False)


def test_3():
    verify_grammar_against_bison(
        "test 2", grammar_3, [
            "NUM", "+", "NUM"], True)


def test_4():
    verify_grammar_against_bison("test 4", grammar_4, [], True)


def test_5():
    verify_grammar_against_bison("test 5", grammar_4, [], True)


def test_6():
    verify_grammar_against_bison("test 6", grammar_0, [], True)


def test_7():
    verify_grammar_against_bison("test 5",
                                 grammar_5,
                                 ["ident",
                                  ":",
                                  "ident",
                                  "|",
                                  "ident",
                                  "|",
                                  "ident",
                                  ";"],
                                 True,
                                 delete_outputs=True)


def test_8():
    verify_grammar_against_bison(
        "test 6", grammar_6, [
            "K_A", "K_B", "K_C"], True, delete_outputs=True)


def test_9():
    verify_grammar_against_bison(
        "test 7",
        grammar_7,
        ["K_CREATE"],
        True,
        delete_outputs=False)


def test_10():
    verify_grammar_against_bison("test 8",
                                 grammar_8,
                                 ["K_CREATE",
                                  "K_TABLE",
                                  "IDENTIFIER",
                                  "(",
                                  "IDENTIFIER",
                                  "IDENTIFIER",
                                  ")",
                                  ";"],
                                 True,
                                 delete_outputs=False)


def test_11():
    verify_grammar_against_bison("test 9",
                                 grammar_9,
                                 ["K_CREATE",
                                  "K_TABLE",
                                  "IDENTIFIER",
                                  "(",
                                  "IDENTIFIER",
                                  "IDENTIFIER",
                                  ")",
                                  ";"],
                                 True,
                                 delete_outputs=False)


def test_12():
    verify_grammar("test 7", grammar_7, ["K_CREATE"], True)

def test_conflict_resolution():
    rules = [
        [ "expr", [ "expr", "+", "expr" ] ],
        [ "expr", [ "expr", "*", "expr" ] ],
        [ "expr", [ "NUM" ] ],
        ]
    prec_list_1 = [
            [ Grammar.ASSOC_LEFT, [ "+" ] ],
            [ Grammar.ASSOC_LEFT, [ "*" ] ],
            ]

    prec_list_2 = [
            [ Grammar.ASSOC_LEFT, [ "*" ] ],
            [ Grammar.ASSOC_LEFT, [ "+" ] ],
            ]

    grammar = Grammar("test", rules)
    pda = PDA(grammar)
    assert len(pda.conflicts) == 4
    assert len(pda.states) == 7

    grammar = Grammar("test", rules, associativity = prec_list_1)
    pda = PDA(grammar)
    assert len(pda.conflicts) == 0
    assert len(pda.states) == 7

    assert len(pda.states[5].actions) == 0
    assert len(pda.states[6].actions) == 1

    assert "+" in pda.states[6].actions
    assert len(pda.states[6].actions["+"]) == 1
    assert pda.states[6].actions["+"][0].get_action_name() == "shift"

    grammar = Grammar("test", rules, associativity = prec_list_2)
    pda = PDA(grammar)
    assert len(pda.conflicts) == 0
    assert len(pda.states) == 7

    assert len(pda.states[5].actions) == 1
    assert len(pda.states[6].actions) == 0

    assert "*" in pda.states[5].actions
    assert len(pda.states[5].actions["*"]) == 1
    assert pda.states[5].actions["*"][0].get_action_name() == "shift"


