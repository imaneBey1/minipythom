from lark import Lark, Transformer
from anytree import Node, RenderTree
from anytree.exporter import DotExporter
import sys
import os

# Grammaire MiniPython (INLINE - pas besoin de fichier séparé)
grammar = """
start: decl* stmt*

decl: type var_list ";"
var_list: CNAME ("," CNAME)*

stmt: assign | print_stmt

assign: CNAME "=" expr ";"
print_stmt: "print" "(" expr ")" ";"

?expr: expr "+" expr -> add
    | expr "-" expr -> sub
    | NUMBER
    | CNAME

type: "int" | "float" | "bool" | "string"

%import common.CNAME
%import common.NUMBER
%import common.WS
%ignore WS
"""

# PARSER GLOBAL (accessible partout)
parser = Lark(grammar, start="start", parser='lalr')

class SyntaxTransformer(Transformer):
    def decl(self, items):
        return ("decl", items[1], items[0])
    def var_list(self, items):
        return [str(item) for item in items]
    def assign(self, items):
        return ("assign", str(items[0]), items[1])
    def print_stmt(self, items):
        return ("print", items[0])
    def add(self, items): return ("+", items[0], items[1])
    def sub(self, items): return ("-", items[0], items[1])
    def NUMBER(self, n): return int(n)
    def CNAME(self, n): return str(n)

class SemanticTransformer:
    def __init__(self):
        self.symbol_table = {}
    
    def check(self, ast_list):
        new_ast = []
        for stmt in ast_list:
            if stmt[0] == "decl":
                vars_list = stmt[1]
                typ = stmt[2]
                for var in vars_list:
                    if var in self.symbol_table:
                        raise Exception(f"Variable {var} déjà déclarée")
                    self.symbol_table[var] = typ
                new_ast.append(stmt)
            elif stmt[0] == "assign":
                var = stmt[1]
                if var not in self.symbol_table:
                    raise Exception(f"Variable {var} non déclarée")
                new_ast.append(stmt)
            elif stmt[0] == "print":
                new_ast.append(stmt)
        return new_ast

def execute(ast, symbol_table):
    runtime = {var: None for var in symbol_table}
    
    def eval_expr(expr):
        if isinstance(expr, int): return expr
        if isinstance(expr, str): return runtime.get(expr, 0)
        if isinstance(expr, tuple):
            op = expr[0]
            if op == "+": return eval_expr(expr[1]) + eval_expr(expr[2])
            if op == "-": return eval_expr(expr[1]) - eval_expr(expr[2])
        return 0
    
    for stmt in ast:
        if stmt[0] == "assign":
            runtime[stmt[1]] = eval_expr(stmt[2])
        elif stmt[0] == "print":
            print(eval_expr(stmt[1]))

def run_minipython_file(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            source = f.read()
    except FileNotFoundError:
        print(f"❌ Fichier {filename} introuvable")
        return
    
    print("=== 1. ANALYSE LEXICALE ===")
    tokens = list(parser.lex(source))  # ✅ parser maintenant global
    for t in tokens: print(t)
    
    print("\n=== 2. ANALYSE SYNTAXIQUE ===")
    tree = parser.parse(source)
    ast_syntax = SyntaxTransformer().transform(tree)
    print(ast_syntax)
    
    print("\n=== 3. ANALYSE SÉMANTIQUE ===")
    semantic = SemanticTransformer()
    ast_semantic = semantic.check(ast_syntax)
    print("Table des symboles:", semantic.symbol_table)
    
    print("\n=== 4. EXÉCUTION ===")
    execute(ast_semantic, semantic.symbol_table)

def main():
    print("🚀 COMPILATEUR MINIPYTHON - TP N°4")
    
    if len(sys.argv) == 2:
        filename = sys.argv[1]
        if not filename.endswith('.minipython'):
            filename += '.minipython'
        run_minipython_file(filename)
    else:
        print("Usage: python minipython_compiler.py test.minipython")

if __name__ == "__main__":
    main()
