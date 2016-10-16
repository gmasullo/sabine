import pprint
import context
from context import sabine
from sabine import GabrielLoader
from sabine.SemanticValuesManager import SemanticValuesManager

grammar_filename = context.get_grammar_bundled_grammar_full_path("InfixCalculator.sg")

grammar_data = GabrielLoader.get_parser_data(grammar_filename,False)
pprint.PrettyPrinter(depth=6).pprint(grammar_data)

