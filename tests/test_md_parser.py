from scripts.md_to_ast_parser import parse_markdown_to_ast
def test_parser():
    ast=parse_markdown_to_ast('# Title\nIntro\n## Sub 1\nContent 1\n## Sub 2\nContent 2'); assert ast.children[0].title=='Title'; assert len(ast.children[0].children)==2
