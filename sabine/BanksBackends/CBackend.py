#
#  THIS CODE ABSOLUTELY NEED A SEVERE REFACTORING (like all the sabine code)
#
import os
import operator
from copy import copy

from sabine.Ignore import MoreInput, ContextDepToken, Ignore
from sabine.nfa import NFA
from sabine.dfa import DFA
from sabine import NFAlib as NFAlib


class CBackend:
    IDENT = 0
    CHAR = 1
    NUMBER = 2
    SIZE = 3
    CXT = 4
    LINE = 5
    COL = 6
    TYPE = 7
    TOKEN_TYPE = 8
    PUSH_TOKENIZER = 9
    POP_TOKENIZER = 10
    TOKEN_TYPE_STRING = 8
    rule_translator_dfa = DFA(NFA.alternative([
        NFA.sequence([
            NFA.i("$"),
            NFA.plus(NFA.chars_set([["0", "9"]]))], NUMBER),
        NFA.sequence([
            NFA.s("$c_"),
            NFA.plus(NFA.chars_set([["0", "9"]]))], COL),
        NFA.sequence([
            NFA.s("$l_"),
            NFA.plus(NFA.chars_set([["0", "9"]]))], LINE),
        NFA.sequence([
            NFA.s("$t_"),
            NFA.plus(NFA.chars_set([["0", "9"]]))], TYPE),
        NFA.sequence([
            NFA.i("@"),
            NFAlib.c_identifier()], TOKEN_TYPE),
        NFA.sequence([
            NFA.i("@"),
            NFAlib.quoted_string()], TOKEN_TYPE_STRING),
        NFA.sequence([
            NFA.s("$phtknz_"),
            NFAlib.c_identifier()], PUSH_TOKENIZER),
        NFA.s("$potknz", POP_TOKENIZER),
        NFA.s("$size", SIZE),
        NFA.s("$cxt", CXT),
        NFA.s('\n', CHAR),
        NFAlib.dot(CHAR),
    ]))

    def __init__(self):
        self.context_tokens = {}
        self.symbols_idx = {}

    def __translate_rule(self, text, output_stream, rule_size,
                         rule, symbols_type, type_descriptors, tknzr_idx):
        text = str(text)
        start_idx = 0
        llen = len(text)
        while start_idx < llen:
            ret = self.rule_translator_dfa.run(
                text, consume_all_input=False, start_idx=start_idx)
            if not ret[0]:
                raise ValueError(
                    "Invalid dollar argument '%s' while generating rule '%s'" %
                    (ret[3], rule))
            code = ret[1][0]
            s = ret[3]
            if code == self.CHAR:
                output_stream.write(s)
            elif code == self.COL:
                num = int(s[3:])
                if num > rule_size or num <= 0:
                    raise ValueError(
                        "Accessing line number outside rule boundaries "
                        "(used:%d, max allowed:%d) on rule:\n\t%s" %
                        (num, rule_size, rule))
                el = "sem_values[%d].end_loc.col" % num
                output_stream.write(el)
            elif code == self.TOKEN_TYPE_STRING:
                ss = s[2:-1]
                if ss not in self.symbols_idx:
                    raise ValueError("Symbol '%s' not defined" % ss)
                el = "%d /* %s */" % (self.symbols_idx[ss], ss)
                output_stream.write(el)
            elif code == self.TOKEN_TYPE:
                t_name = s[1:]
                if t_name not in self.symbols_idx:
                    raise ValueError("Symbol '%s' not defined" % t_name)
                el = "%d /* %s */" % (self.symbols_idx[t_name], t_name)
                output_stream.write(el)
            elif code == self.LINE:
                num = int(s[3:])
                if num > rule_size or num <= 0:
                    raise ValueError(
                        "Accessing line number outside rule boundaries "
                        "(used:%d, max allowed:%d) on rule:\n\t%s" %
                        (num, rule_size, rule))
                el = "sem_values[%d].end_loc.line" % num
                output_stream.write(el)

            elif code == self.TYPE:
                num = int(s[3:])
                if num > rule_size:
                    raise ValueError(
                        "Accessing semathic value outside rule boundaries "
                        "(used:%d, max allowed:%d) on rule:\n\t%s" %
                        (num, rule_size, rule))
                if num == 0:
                    el = "lookahead_idx"
                else:
                    el = "sem_values[%d].idx" % num
                output_stream.write(el)

            elif code == self.PUSH_TOKENIZER:
                tname = s[8:]
                tkzr = tknzr_idx[tname]
                output_stream.write("       // PUSHING\n")
                output_stream.write("#ifdef SAB_TRACE_TOKENIZER\n")
                output_stream.write(
                    "       printf(\"Tokenizer - Pushing "
                    "tokenizer: %s, %d\\n\");\n" %
                    (tname, tkzr))
                output_stream.write("#endif\n")
                output_stream.write(
                    "       tokenizer->tknzr_stack"
                    "[++(tokenizer->tknzr_stack_ptr)] = %d;\n" %
                    tkzr)
            elif code == self.POP_TOKENIZER:
                output_stream.write("       // POPPIN\n")
                output_stream.write("       (tokenizer->tknzr_stack_ptr)--;\n")
                output_stream.write("#ifdef SAB_TRACE_TOKENIZER\n")
                output_stream.write(
                    "       printf(\"Tokenizer - gia Popped toknizer: %d\\n\","
                    "tokenizer->tknzr_stack[tokenizer->tknzr_stack_ptr]);\n")
                output_stream.write("#endif\n")
            elif code == self.NUMBER:
                num = int(s[1:])
                if num > rule_size:
                    raise ValueError(
                        "Accessing semathic value outside rule boundaries "
                        "(used:%d, max allowed:%d) on rule:\n\t%s" %
                        (num, rule_size, rule))
                if num == 0:
                    el = "sab_res->sem_value"
                    symb = rule.LH
                else:
                    el = "sem_values[%d].sem_value" % num
                    symb = rule.RH[num - 1]
                if symb not in symbols_type:
                    raise ValueError("No type defined for symbol '%s'" % symb)
                typ = symbols_type[symb]
                if typ not in type_descriptors:
                    raise ValueError(
                        "Type defined for symbol '%s' is '%s' "
                        "and is not defined" %
                        (symb, typ))
                tgt_member = type_descriptors[typ][1]
                el = el + ".%s" % (tgt_member)
                output_stream.write(el)
            elif code == self.SIZE:
                output_stream.write("%d" % rule_size)
            elif code == self.CXT:
                output_stream.write("context")

            start_idx = start_idx + len(s)

    def __generate_rules(self, output_stream, rules, nonterminals_idx):
        output_stream.write(
            "static struct { int rule_id; const char * descr;"
            "int n_right_symbol; int reduced_symbol; }\nsab_rules[] = {\n")
        for i in range(len(rules)):
            rule = rules[i]
            str = "  { "
            str = str + " .rule_id = %d, " % i
            str = str + " .descr = \"%s\", " % rule
            str = str + " },\n"
            output_stream.write(str)
        output_stream.write("};\n")

    def generate_symbol_tables(
            self, output_stream, nonterminals, terminals, symb_descr):
        output_stream.write("""static struct {
        const char * label;
        } sab_symbols[] = {
""")
        output_stream.write("// NON TERMINAL\n")
        for t in sorted(terminals.items(), key=operator.itemgetter(1)):
            label = t[0]
            if label in symb_descr:
                label = symb_descr[label]
            output_stream.write(
                "  { .label=\"%s\"/* %d */ },\n" %
                (label, t[1]))
        output_stream.write("// TERMINAL\n")
        for t in sorted(nonterminals.items(), key=operator.itemgetter(1)):
            label = t[0]
            if label in symb_descr:
                label = symb_descr[label]
            output_stream.write(
                "  { .label=\"%s\"/* %d */ },\n" %
                (label, t[1]))

        output_stream.write("};\n")

    def __generate_single_rule_bracket_action(
            self, action, output_stream, rule,
            symbols_type, types_definition, tknzr_idx):
        if isinstance(action, type("")):
            action = [action]

        assert(isinstance(action, type([])))

        cmd = action[0]

        if cmd == 'pushtknr':
            assert(len(action) == 2)
            tname = action[1]
            tkzr = tknzr_idx[tname]
            output_stream.write("       // PUSHING\n")
            output_stream.write("#ifdef SAB_TRACE_TOKENIZER\n")
            output_stream.write(
                "       printf(\"Tokenizer - "
                "Pushing tokenizer: %s, %d\\n\");\n" %
                (tname, tkzr))
            output_stream.write("#endif\n")
            output_stream.write(
                "       tokenizer->tknzr_stack"
                "[++(tokenizer->tknzr_stack_ptr)] = %d;\n" %
                tkzr)
        elif cmd == 'poptknr':
            if(len(action) != 1):
                print("---->", len(action), action)
                raise ValueError("Action '%s' take no argument" % cmd)
            output_stream.write("       // POPPIN\n")
            output_stream.write("       (tokenizer->tknzr_stack_ptr)--;\n")
            output_stream.write("#ifdef SAB_TRACE_TOKENIZER\n")
            output_stream.write("       printf(\"Tokenizer - Popped "
                                "toknizer: %d\\n\", tokenizer->tknzr_stack"
                                "[tokenizer->tknzr_stack_ptr]);\n")
            output_stream.write("#endif\n")
        else:
            raise ValueError(
                "Function call is not support by BanksGenerator "
                "(rule: %d, func: '%s')" %
                (rule.idx, action))

    def __generate_single_rule_code(
            self, output_stream, rule, symbols_type,
            types_definition, tknzr_idx):
        action = rule.data
        assert(action is not None)
        if isinstance(action, type("")) or isinstance(action, type(
                [])):  # this is funciton call (not yet supported by banks)
            self.__generate_single_rule_bracket_action(
                action, output_stream, rule,
                symbols_type, types_definition, tknzr_idx)
        else:
            code_block = action.get_text()
            output_stream.write(
                "#line %d \"%s\"\n" %
                (code_block.line, code_block.filename))
            self.__translate_rule(code_block, output_stream, len(
                rule.RH), rule, symbols_type, types_definition, tknzr_idx)

    def generate_midrule_function(
            self, output_stream, context, states,
            rules, symbols_type, types_definition, tknzr_idx):
        output_stream.write("""
static int sab_midrule(
        SAB_CONTEXT_TYPE context,
        int state,
        sab_stack_element_t * sem_values, sab_tokenizer_t * tokenizer) {
    int return_value;
    return_value = 1;
   switch(state) {
""")
        for state in states:
            if len(state.data_lst):
                # check that there is only a rule in the core
                # of this state. otherwise there will be
                # ambiguity.
                if len(state.core) > 1:
                    raise ValueError(
                        "State %d is having subrule but is also matching "
                        "more rule. This ambiguous and not permitted" %
                        state)
                output_stream.write(
                    "case %d: sem_values -= %d; // adjust the "
                    "stack pointer to get at the begin of prods "
                    "for this rule\n" %
                    (state.idx, state.core[0].pos))
                assert(len(state.data_lst[0]) == 3)
                rule_size = state.data_lst[0][0]
                action = state.data_lst[0][1]
                rule = state.data_lst[0][2]

                if isinstance(action, type("")) or isinstance(action, type(
                        [])):  # this is funciton call (not yet supported)
                    self.__generate_single_rule_bracket_action(
                        action, output_stream, rule,
                        symbols_type, types_definition, tknzr_idx)
                else:
                    code_block = action.get_text()
                    output_stream.write(
                        "#line %d \"%s\"\n" %
                        (code_block.line, code_block.filename))
                    self.__translate_rule(
                        action.get_text(),
                        output_stream,
                        rule_size,
                        rule,
                        symbols_type,
                        types_definition,
                        tknzr_idx)

                output_stream.write("break;\n")
        output_stream.write("""}
   return 0;
   };
""")

    def generate_reduce_function(self, output_stream, context,
                                 states, rules, symbols_type,
                                 types_definition, tknzr_idx):
        if context == "":
            context = "void *"
        output_stream.write("""
static int sab_reduce(sab_stack_element_t * sab_res,
        %s context,
        int reduced_rule,
        int reduced_rule_size,
        sab_stack_element_t * sem_values,
        int lookahead_idx,
        sab_tokenizer_t * tokenizer) {
    int return_value;
    return_value = 1;
   switch(reduced_rule) {
""" % context)
        for rule in rules:
            if rule.data is not None:
                output_stream.write(
                    "     case %d: // %s\n{\n" %
                    (rule.idx, rule))
                self.__generate_single_rule_code(
                    output_stream, rule, symbols_type,
                    types_definition, tknzr_idx)
                output_stream.write("     \n}\n   break;\n")
            else:
                output_stream.write(
                    "// rule %s (is handled in default)\n" %
                    rule)
        output_stream.write("""
       default:
         // default is copy the first value of the rule as result
         // this is the same as doing nothing (the returned element
         // is already in right place
        return_value = 0;
        break;
    }
    return return_value;
}\n""")

    def generate_table(self, output_stream, name, values, n_cols=15, digits=9):
        output_stream.write("static int %s[%d] = {\n  " % (name, len(values)))
        ln = len(values)
        must_write_idx = True
        for i in range(ln):
            n = values[i]
            if must_write_idx:
                output_stream.write(" /* %04d */ " % i)
            must_write_idx = False
            output_stream.write("%*d" % (digits, n))
            if i < ln - 1:
                output_stream.write(",")
            if i % n_cols == n_cols - 1:
                output_stream.write("\n  ")
                must_write_idx = True
        output_stream.write("\n};\n")

    def __get_token_name(self, tok_name):
        if len(tok_name) == 1:
            return "sab_token_%d" % ord(tok_name)
        return "sab_token_%s" % tok_name

    def __generate_token_actions(self, output_stream, tokenizers,
                                 tokens_idx, tknzr_idx,
                                 types_definition, type_descriptors):
        output_stream.write("""static int do_token_action(
      sab_tokenizer_t * tknzr,
      SAB_CONTEXT_TYPE context,
      int tknzr_idx,
      sab_stack_element_t * lookahead) {\n""")

        output_stream.write("  int skip_type = 0;\n switch(tknzr_idx) {\n")
        for tok_idx in range(len(tokenizers)):
            tok = tokenizers[tok_idx]
            output_stream.write("    case %d: // %s\n" % (tok_idx, tok.name))
            output_stream.write("      switch(lookahead->idx) {\n")
            for tok_name in tok.token_actions:
                if tok_name not in tokens_idx:
                    continue
                output_stream.write("  // ---> %s\n" % tok_name)
                data = tok.token_actions[tok_name]
                tk_idx = tokens_idx[tok_name]
                output_stream.write(
                    "       case %d: {// %s action: %s\n" %
                    (tk_idx, tok_name, data))
                if not self.generate_token_action(
                        output_stream, tok_idx, tok_name,
                        data, tknzr_idx, tokens_idx,
                        types_definition, type_descriptors):
                    output_stream.write("       } skip_type = 1; break;\n")
                else:
                    output_stream.write("       } break;\n")
            output_stream.write("      }\n")
            output_stream.write("    break;\n")
        output_stream.write("  }")

        output_stream.write("return skip_type; }")

    def generate_token_action(self, output_stream, tok_idx, tok_name,
                              data, tknzr_idx, tokens_idx,
                              types_definition, type_descriptors):

        tokens_idx
        if isinstance(data, type("")):
            data = [data]

        if isinstance(data, type([])):
            cmd = data[0]

            if cmd == 'pushtknr':
                tname = data[1]
                tkzr = tknzr_idx[tname]
                output_stream.write("       // PUSHING\n")
                output_stream.write("#ifdef SAB_TRACE_TOKENIZER\n")
                output_stream.write(
                    "       printf(\"Tokenizer - "
                    "Pushing tokenizer: %s, %d\\n\");\n" %
                    (tname, tkzr))
                output_stream.write("#endif\n")
                output_stream.write(
                    "       tknzr->tknzr_stack"
                    "[++(tknzr->tknzr_stack_ptr)] = %d;\n" %
                    tkzr)
            elif cmd == 'poptknr':
                output_stream.write("       // POPPIN\n")
                output_stream.write("       (tknzr->tknzr_stack_ptr)--;\n")
                output_stream.write("#ifdef SAB_TRACE_TOKENIZER\n")
                output_stream.write(
                    "       printf(\"Tokenizer - Popped toknizer: %d\\n\","
                    "tknzr->tknzr_stack[tknzr->tknzr_stack_ptr]);\n")
                output_stream.write("#endif\n")
            else:
                raise ValueError(
                    "Wrong action for token '%s' "
                    "(idx:%d) is not handled  '%s'" %
                    (tok_name, tok_idx, cmd))
        elif isinstance(data, ContextDepToken):
            lst = []

            for tok in data.tokens:
                if tok[0] not in tokens_idx:
                    raise ValueError(
                        "Token '%s' defined in action but not used anywhare" %
                        (tok[0]))

                assert(tok[0] in tokens_idx)
                lst.append(NFA.s("@" + tok[0], tok))
                lst.append(NFA.s("$" + tok[0], tok[1]))
            lst.append(NFA.s('$$', self.TYPE))
            lst.append(NFA.s('$cxt', self.CXT))
            lst.append(NFA.s('\n', self.CHAR))
            lst.append(NFAlib.dot(self.CHAR))
            translator = DFA(NFA.alternative(lst))
            text = data.action
            start_idx = 0
            llen = len(text)
            while start_idx < llen:
                ret = translator.run(
                    text, consume_all_input=False, start_idx=start_idx)
                if not ret[0]:
                    raise ValueError("Invalid dollar argument '%s'" % (ret[3]))
                code = ret[1][0]
                s = ret[3]
                if code == self.CHAR:
                    output_stream.write(s)
                elif code == self.CXT:
                    output_stream.write("context")
                elif code == self.TYPE:
                    output_stream.write("lookahead->string")
                elif isinstance(code, type([])) and len(code) == 2:
                    tok_name = code[0]
                    tok_type = code[1]
                    assert(tok_name in tokens_idx)
                    if tok_type is None:
                        t = "token_type_no_type"
                    else:
                        t = str(types_definition[tok_type])
                    output_stream.write(
                        "(lookahead->idx = %d, lookahead->type = %s)" %
                        (tokens_idx[tok_name], t))
                elif isinstance(code, type("")):
                    assert(code in type_descriptors)
                    output_stream.write(
                        "lookahead->sem_value.%s" %
                        type_descriptors[code][1])
                else:
                    assert(False)

                start_idx = start_idx + len(s)
            return False
        else:
            raise ValueError(
                "Action for token '%s' (idx:%s) "
                "is not handled by this backend" %
                (tok_name, tok_idx))

        return True

    def __generate_symbols_index(self, banks_data):
        terminals = banks_data.terminals_idx
        nonterminals = banks_data.nonterminals_idx

        idx = 0
        for t in sorted(terminals.items(), key=operator.itemgetter(1)):
            label = t[0]
            self.symbols_idx[label] = idx
            idx = idx + 1
        for t in sorted(nonterminals.items(), key=operator.itemgetter(1)):
            label = t[0]
            self.symbols_idx[label] = idx
            idx = idx + 1

    def generate(self, banks_data):
        all_types = copy(banks_data.used_types)
        for f in banks_data.symbols_types:
            ty = banks_data.symbols_types[f]
            if ty not in all_types:
                _id = len(all_types)
                all_types[ty] = _id

        self.__generate_symbols_index(banks_data)

        with banks_data.OutputFile(banks_data.output_file_name + ".h")\
                as output_stream:
            output_stream.write("#ifndef HELLO_H\n#define HELLO_H\n")
            if banks_data.semcontext is not None \
               and banks_data.semcontext != "":
                output_stream.write(
                    "#define SAB_CONTEXT_TYPE %s\n" %
                    banks_data.semcontext)
            else:
                output_stream.write("""#ifndef SAB_CONTEXT_TYPE
#define SAB_CONTEXT_TYPE void *
#endif\n""")
            self.generate_semanthic_type(
                output_stream, all_types, banks_data.types_definition)
            filename = os.path.join(banks_data.runtime_path, "definitions.h")
            output_stream.insert_file(filename)
            output_stream.write("enum tokens {\n")
            for t in sorted(banks_data.terminals_idx.items(),
                            key=operator.itemgetter(1)):
                token = t[0]
                if token == "$end":
                    output_stream.write(
                        "  sab_eof = %d,\n" %
                        (banks_data.terminals_idx[token]))
                elif token == "$invalid_char":
                    output_stream.write(
                        "  sab_invalid_char = %d,\n" %
                        (banks_data.terminals_idx[token]))
                elif token == "$error":
                    output_stream.write(
                        "  sab_error = %d,\n" %
                        (banks_data.terminals_idx[token]))
                else:
                    assert(token[0] != '$')
                    output_stream.write(
                        "  %s = %d,\n" %
                        (self.__get_token_name(token),
                         banks_data.terminals_idx[token]))
            output_stream.write("};\n")

            output_stream.write("enum { token_type_ignore = %d, "
                                "token_type_more_input = %d, "
                                "token_type_no_type = %d };\n" %
                                (banks_data.TokenizerTables.IgnoreId,
                                 banks_data.TokenizerTables.MoreInputId,
                                 banks_data.TokenizerTables.NoTypeId))
            output_stream.write("#endif // HELLO_H\n")

        with banks_data.OutputFile(banks_data.output_file_name + ".c") \
                as output_stream:
            for pcode in banks_data.precode:
                output_stream.write(
                    "\n#line %d \"%s\"\n" %
                    (pcode.line, pcode.filename))
                output_stream.write("%s\n" % pcode)
            if banks_data.semcontext is not None and \
               banks_data.semcontext != "":
                output_stream.write(
                    "#define SAB_CONTEXT_TYPE %s\n" %
                    banks_data.semcontext)
            else:
                output_stream.write("""#ifndef SAB_CONTEXT_TYPE
#define SAB_CONTEXT_TYPE void *
#endif\n""")
            self.generate_semanthic_type(
                output_stream, all_types, banks_data.types_definition)
            filename = os.path.join(banks_data.runtime_path, "definitions.h")
            output_stream.insert_file(filename)
            self.generate_semanthic_type_calls(
                output_stream, banks_data.used_types,
                banks_data.types_definition)
            filename = os.path.join(banks_data.runtime_path, "leading.c")
            output_stream.insert_file(filename)
            filename = os.path.join(banks_data.runtime_path, "sem_value.c")
            output_stream.insert_file(filename)

            output_stream.write("enum { token_type_ignore = %d, "
                                "token_type_more_input = %d, "
                                "token_type_no_type = %d };\n" %
                                (
                                    banks_data.TokenizerTables.IgnoreId,
                                    banks_data.TokenizerTables.MoreInputId,
                                    banks_data.TokenizerTables.NoTypeId
                                ))

            for tok in banks_data.tokenizers:
                i = tok.id
                output_stream.write("// tokenizer name: '%s'\n" % tok.name)
                t_name = "input_trans_%d" % i
                self.generate_table(
                    output_stream, t_name, tok.input_trans_table)
                for idx in range(len(tok.states)):
                    state_ori = tok.states[idx]
                    t_name = "state_transictions_%d_%d" % (i, idx)
                    self.generate_table(output_stream, t_name, state_ori)

            output_stream.write("enum tokens {\n")
            for t in sorted(banks_data.terminals_idx.items(),
                            key=operator.itemgetter(1)):
                token = t[0]
                if token == "$end":
                    output_stream.write(
                        "  sab_eof = %d,\n" %
                        (banks_data.terminals_idx[token]))
                elif token == "$invalid_char":
                    output_stream.write(
                        "  sab_invalid_char = %d,\n" %
                        (banks_data.terminals_idx[token]))
                elif token == "$error":
                    output_stream.write(
                        "  sab_error = %d,\n" %
                        (banks_data.terminals_idx[token]))
                else:
                    assert(token[0] != '$')
                    output_stream.write(
                        "  %s = %d,\n" %
                        (self.__get_token_name(token),
                         banks_data.terminals_idx[token]))
            output_stream.write("};\n")

            for tok in banks_data.tokenizers:
                i = tok.id
                output_stream.write(
                    "static int * sab_state_vectors_%d[] = {\n" % i)
                for idx in range(len(tok.states)):
                    t_name = "state_transictions_%d_%d" % (i, idx)
                    output_stream.write("  %s," % t_name)
                output_stream.write("\n};\n")

            output_stream.write(
                "static struct sab_tknzr_tables sab_tokenizers[] = {\n")
            for tok_tables in banks_data.tokenizers:
                output_stream.write("{\n")
                output_stream.write("  .name = \"%s\",\n" % tok_tables.name)
                output_stream.write(
                    "  .n_inputs = %d,\n" % len(
                        tok_tables.input_trans))
                output_stream.write(
                    "  .state_vectors = sab_state_vectors_%d,\n" %
                    tok_tables.id)
                output_stream.write(
                    "  .input_translation = input_trans_%d,\n" %
                    tok_tables.id)
                output_stream.write("},\n")
            output_stream.write("};\n")

            output_stream.write("enum { sab_neg_inf=%d, "
                                "sab_neg_inf_accept=%d };\n" %
                                (
                                    banks_data.parser.neg_inf,
                                    banks_data.parser.neg_inf_accept
                                ))
            output_stream.write(
                "enum { sab_table_size = %d };\n" % len(
                    banks_data.parser.sab_table))
            self.generate_table(
                output_stream,
                "sab_check",
                banks_data.parser.sab_check)
            self.generate_table(
                output_stream,
                "sab_pact",
                banks_data.parser.sab_pact)
            self.generate_table(
                output_stream,
                "sab_table",
                banks_data.parser.sab_table)
            self.generate_table(
                output_stream,
                "sab_def_reduces",
                banks_data.parser.def_reduces)

            lhs = []
            rhs = []
            for rule in banks_data.parser.rules:
                lhs.append(banks_data.nonterminals_idx[rule.LH])
                rhs.append(len(rule.RH))

            self.generate_table(output_stream, "sab_rules_lh_symbol", lhs)
            self.generate_table(output_stream, "sab_rules_rh_size", rhs)
            self.generate_symbol_tables(
                output_stream,
                banks_data.nonterminals_idx,
                banks_data.terminals_idx,
                banks_data.symb_descr)
            self.__generate_rules(
                output_stream,
                banks_data.parser.rules,
                banks_data.nonterminals_idx)

            self.generate_reduce_function(output_stream, banks_data.semcontext,
                                          banks_data.parser.states,
                                          banks_data.parser.rules,
                                          banks_data.symbols_types,
                                          banks_data.types_definition,
                                          banks_data.tknzr_idx)
            self.generate_midrule_function(output_stream,
                                           banks_data.semcontext,
                                           banks_data.parser.states,
                                           banks_data.parser.rules,
                                           banks_data.symbols_types,
                                           banks_data.types_definition,
                                           banks_data.tknzr_idx)

            self.__generate_token_actions(
                output_stream,
                banks_data.tokenizers,
                banks_data.terminals_idx,
                banks_data.tknzr_idx,
                all_types,
                banks_data.types_definition)
            filename = os.path.join(banks_data.runtime_path, "tokenizer.c")
            output_stream.insert_file(filename)
            filename = os.path.join(banks_data.runtime_path, "parser.c")
            output_stream.insert_file(filename)
            for pcode in banks_data.postcode:
                output_stream.write(
                    "\n#line %d \"%s\"\n" %
                    (pcode.line, pcode.filename))
                output_stream.write("\n%s\n" % pcode)

    def generate_semanthic_type(
            self, output_stream, used_type, type_descriptors):
        output_stream.write("union sem_type {\n")
        for ty in used_type:
            if ty is None or ty == Ignore or ty == MoreInput or isinstance(
                    ty, ContextDepToken):
                continue
            if ty not in type_descriptors:
                raise ValueError(
                    "Token type '%s' not handled by this tokenizer" %
                    ty)
            d = type_descriptors[ty]
            target_type = d[0]
            member_name = d[1]
            output_stream.write("  %s %s;\n" % (target_type, member_name))
        output_stream.write("};\n")

    def generate_semanthic_type_calls(
            self, output_stream, used_type, type_descriptors):
        for ty in used_type:
            if ty is None or ty == Ignore or ty == MoreInput or isinstance(
                    ty, ContextDepToken):
                continue
            if ty not in type_descriptors:
                raise ValueError(
                    "Token type '%s' not handled by this tokenizer" %
                    ty)
            d = type_descriptors[ty]
            target_type = d[0]
            target_func = d[2]
            if target_func is None:
                continue
            output_stream.write(
                "%s %s(const char *);\n" %
                (target_type, target_func))
        output_stream.write(
            "static void sab_semanthic_switch(struct "
            "sab_stack_element_s * lookahead) {\n")
        output_stream.write("switch(lookahead->type) {\n")

        for ty in used_type:
            if ty is None or ty == Ignore or ty == MoreInput or isinstance(
                    ty, ContextDepToken):
                continue
            if ty not in type_descriptors:
                raise ValueError(
                    "Token type '%s' not handled by this tokenizer op" %
                    ty)
            d = type_descriptors[ty]
            target_member = d[1]
            target_function = d[2]
            if target_function is None:
                continue
            output_stream.write(
                "case %d: lookahead->sem_value.%s =\
                    %s(lookahead->string); break;\n" %
                (used_type[ty], target_member, target_function))
        output_stream.write("}\n")
        output_stream.write("}\n")
