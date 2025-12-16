# analyse_lark_corrige.py
from lark import Lark, Transformer
from anytree import Node, RenderTree
from anytree.exporter import DotExporter
import os

class SemanticTransformer(Transformer):
    def __init__(self):
        super().__init__()
        self.symbol_table = {}
        self.tac_code = []
        self.temp_counter = 0
        self.label_counter = 0
    
    def decl(self, items):
        var_list = items[1] if len(items) > 1 else items[0]
        type_name = "int"
        
        if not isinstance(var_list, list):
            var_list = [var_list]
        
        for var in var_list:
            if var in self.symbol_table:
                raise Exception(f"Erreur sémantique : variable {var} déjà déclarée")
            self.symbol_table[var] = type_name
            self.tac_code.append(f"DECLARE {var} : {type_name}")
        
        return ('decl(L-attribué)', var_list, type_name)
    
    def var_list(self, items):
        return [str(item) for item in items]
    
    def assign(self, items):
        var_name = str(items[0])
        expr_result = items[1]
        
        if var_name not in self.symbol_table:
            raise Exception(f"Erreur sémantique : variable {var_name} non déclarée")
        
        if isinstance(expr_result, tuple) and len(expr_result) == 3:
            _, expr_node, temp_var = expr_result
            self.tac_code.append(f"STORE {var_name}, {temp_var}")
            return ('assign(S-attribué)', var_name, expr_node, temp_var)
        else:
            temp_var = f"t{self.temp_counter}"
            self.temp_counter += 1
            if isinstance(expr_result, tuple) and expr_result[0] == 'number(S-attribué)':
                self.tac_code.append(f"LOAD {temp_var}, {expr_result[1]}")
            self.tac_code.append(f"STORE {var_name}, {temp_var}")
            return ('assign(S-attribué)', var_name, expr_result, temp_var)
    
    def add(self, items):
        left, right = items
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        
        if isinstance(left, tuple) and len(left) == 3:
            left_var = left[2]
        else:
            left_var = left
        
        if isinstance(right, tuple) and len(right) == 3:
            right_var = right[2]
        else:
            right_var = right
        
        self.tac_code.append(f"ADD {temp_var}, {left_var}, {right_var}")
        return ('add(S-attribué)', left, right, temp_var)
    
    def sub(self, items):
        left, right = items
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        
        left_var = left[2] if isinstance(left, tuple) and len(left) == 3 else left
        right_var = right[2] if isinstance(right, tuple) and len(right) == 3 else right
        
        self.tac_code.append(f"SUB {temp_var}, {left_var}, {right_var}")
        return ('sub(S-attribué)', left, right, temp_var)
    
    def mult(self, items):
        left, right = items
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        
        left_var = left[2] if isinstance(left, tuple) and len(left) == 3 else left
        right_var = right[2] if isinstance(right, tuple) and len(right) == 3 else right
        
        self.tac_code.append(f"MUL {temp_var}, {left_var}, {right_var}")
        return ('mult(S-attribué)', left, right, temp_var)
    
    def div(self, items):
        left, right = items
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        
        left_var = left[2] if isinstance(left, tuple) and len(left) == 3 else left
        right_var = right[2] if isinstance(right, tuple) and len(right) == 3 else right
        
        self.tac_code.append(f"DIV {temp_var}, {left_var}, {right_var}")
        return ('div(S-attribué)', left, right, temp_var)
    
    def number(self, items):
        num = int(items[0])
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        self.tac_code.append(f"LOAD {temp_var}, {num}")
        return ('number(S-attribué)', num, temp_var)
    
    def variable(self, items):
        var_name = str(items[0])
        if var_name not in self.symbol_table:
            raise Exception(f"Erreur sémantique : variable {var_name} non déclarée")
        return ('variable(S-attribué)', var_name, var_name)
    
    def print_stmt(self, items):
        expr = items[0]
        if isinstance(expr, tuple) and len(expr) == 3:
            var_name = expr[2]
        else:
            var_name = expr
        self.tac_code.append(f"PRINT {var_name}")
        return ('print(S-attribué)', expr)
    
    def while_stmt(self, items):
        condition, stmts = items[0], items[1]
        label_start = f"L{self.label_counter}"
        self.label_counter += 1
        label_end = f"L{self.label_counter}"
        self.label_counter += 1
        
        self.tac_code.append(f"{label_start}:")
        
        # Générer le code pour la condition
        if isinstance(condition, tuple) and len(condition) == 5:
            cond_var = condition[4]
            self.tac_code.append(f"JMPF {cond_var}, {label_end}")
        
        # Instructions du while
        for stmt in stmts:
            if isinstance(stmt, tuple) and stmt[0] == 'assign(S-attribué)':
                var_name = stmt[1]
                if len(stmt) > 3:
                    temp_var = stmt[3]
                    self.tac_code.append(f"STORE {var_name}, {temp_var}")
        
        self.tac_code.append(f"JMP {label_start}")
        self.tac_code.append(f"{label_end}:")
        
        return ('while', condition, stmts)
    
    def if_stmt(self, items):
        condition = items[0]
        then_block = items[1]
        else_block = items[2] if len(items) > 2 else []
        
        label_else = f"L{self.label_counter}"
        self.label_counter += 1
        label_end = f"L{self.label_counter}"
        self.label_counter += 1
        
        # Condition
        if isinstance(condition, tuple) and len(condition) == 5:
            cond_var = condition[4]
            self.tac_code.append(f"JMPF {cond_var}, {label_else}")
        
        # Bloc then
        for stmt in then_block:
            if isinstance(stmt, tuple) and stmt[0] == 'assign(S-attribué)':
                var_name = stmt[1]
                if len(stmt) > 3:
                    temp_var = stmt[3]
                    self.tac_code.append(f"STORE {var_name}, {temp_var}")
            elif isinstance(stmt, tuple) and stmt[0] == 'print(S-attribué)':
                expr = stmt[1]
                if isinstance(expr, tuple) and len(expr) == 3:
                    var_name = expr[2]
                    self.tac_code.append(f"PRINT {var_name}")
        
        self.tac_code.append(f"JMP {label_end}")
        self.tac_code.append(f"{label_else}:")
        
        # Bloc else
        for stmt in else_block:
            if isinstance(stmt, tuple) and stmt[0] == 'assign(S-attribué)':
                var_name = stmt[1]
                if len(stmt) > 3:
                    temp_var = stmt[3]
                    self.tac_code.append(f"STORE {var_name}, {temp_var}")
            elif isinstance(stmt, tuple) and stmt[0] == 'print(S-attribué)':
                expr = stmt[1]
                if isinstance(expr, tuple) and len(expr) == 3:
                    var_name = expr[2]
                    self.tac_code.append(f"PRINT {var_name}")
        
        self.tac_code.append(f"{label_end}:")
        
        return ('if', condition, then_block, else_block)
    
    def condition(self, items):
        left, op, right = items[0], str(items[1]), items[2]
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        
        left_var = left[2] if isinstance(left, tuple) and len(left) == 3 else left
        right_var = right[2] if isinstance(right, tuple) and len(right) == 3 else right
        
        op_tac = {'<': 'LT', '>': 'GT', '==': 'EQ', '!=': 'NE', '<=': 'LE', '>=': 'GE'}[op]
        self.tac_code.append(f"{op_tac} {temp_var}, {left_var}, {right_var}")
        
        return ('condition', op, left, right, temp_var)
    
    def stmt_list(self, items):
        return list(items)
    
    def CNAME(self, token):
        return str(token)
    
    def NUMBER(self, token):
        return int(token)

def visualiser_ast(ast, filename="ast_lark.png"):
    """Visualisation de l'AST avec AnyTree"""
    def construire_anytree(noeud, parent=None):
        if isinstance(noeud, tuple):
            nom = noeud[0]
            n = Node(nom, parent=parent)
            for enfant in noeud[1:]:
                if enfant is not None:
                    if isinstance(enfant, list):
                        for item in enfant:
                            construire_anytree(item, n)
                    else:
                        construire_anytree(enfant, n)
            return n
        else:
            return Node(str(noeud), parent=parent)
    
    racine = Node("Program")
    for stmt in ast:
        construire_anytree(stmt, racine)
    
    print("\n=== AST Visuel (Lark) ===")
    for pre, fill, node in RenderTree(racine):
        print(f"{pre}{node.name}")
    
    # Exporter en image
    try:
        DotExporter(racine).to_picture(filename)
        print(f"\n AST exporté en image : {filename}")
    except Exception as e:
        print(f"\n  Impossible d'exporter l'AST: {e}")

def saisie_utilisateur():
    """Permet à l'utilisateur de saisir du code MiniPython"""
    print("\n" + "=" * 60)
    print(" SAISIE DE CODE MINIPYTHON - VERSION LARK")
    print("=" * 60)
    print("Instructions:")
    print("- Tapez votre code ligne par ligne")
    print("- Tapez 'FIN' sur une ligne vide pour terminer")
    print("- Tapez 'AIDE' pour voir la syntaxe")
    print("=" * 60)
    
    lignes = []
    numero_ligne = 1
    
    while True:
        try:
            prompt = f"minipython [{numero_ligne:02d}]> "
            ligne = input(prompt).strip()
            
            if ligne.upper() == 'FIN':
                break
            elif ligne.upper() == 'AIDE':
                print("\n Syntaxe supportée:")
                print("  int x, y;")
                print("  x = 5;")
                print("  y = x + 10;")
                print("  print(x);")
                print("  while(x < 5) { ... }")
                print("  if(x == 1) { ... } else { ... }")
                continue
            elif ligne.upper() == 'AFFICHER':
                if lignes:
                    print("\n Code actuel:")
                    for i, l in enumerate(lignes, 1):
                        print(f"{i:2d}: {l}")
                else:
                    print(" Aucun code saisi")
                continue
            
            if ligne:
                lignes.append(ligne)
                numero_ligne += 1
                
        except KeyboardInterrupt:
            print("\n\\n Saisie interrompue")
            break
        except EOFError:
            break
    
    return '\n'.join(lignes)

def analyser_avec_lark(code_source):
    """Fonction principale d'analyse avec Lark"""
    print("\n" + "=" * 50)
    print(" DÉMARRAGE DE L'ANALYSE AVEC LARK")
    print("=" * 50)
    
    # Vérifier que le fichier de grammaire existe
    if not os.path.exists("minipython.lark"):
        print(" Fichier 'minipython.lark' introuvable")
        print(" Création du fichier...")
        creer_fichier_grammaire()
    
    try:
        # Charger la grammaire
        with open("minipython.lark", "r", encoding="utf-8") as f:
            grammaire = f.read()
        
        # CORRECTION : Supprimer lexer="standard" ou utiliser "basic"
        # parser = Lark(grammaire, start="start", parser="lalr", lexer="standard")  # ANCIEN
        parser = Lark(grammaire, start="start", parser="lalr")  # NOUVEAU - sans lexer
        # OU : parser = Lark(grammaire, start="start", parser="lalr", lexer="basic")  # Alternative
        
        print("✓ Parser Lark créé avec succès")
        
        # Analyse lexicale
        print("\n=== PHASE LEXICALE ===")
        try:
            # CORRECTION : Méthode alternative pour l'analyse lexicale
            tokens = list(parser.lex(code_source))
            print(" Analyse lexicale réussie")
            for i, token in enumerate(tokens[:10]):
                print(f"  {i+1}: {token.type:10} = '{token.value}'")
            if len(tokens) > 10:
                print(f"  ... et {len(tokens) - 10} autres tokens")
        except Exception as e:
            print(f"  Erreur lexicale (peut être normale): {e}")
        
        # Analyse syntaxique
        print("\n=== PHASE SYNTAXIQUE ===")
        try:
            arbre_syntaxique = parser.parse(code_source)
            print(" Analyse syntaxique réussie")
            print(f"Arbre syntaxique (extrait):")
            pretty_output = arbre_syntaxique.pretty()
            lines = pretty_output.split('\n')
            for line in lines[:15]:
                print(f"  {line}")
            if len(lines) > 15:
                print("  ... (arbre tronqué)")
        except Exception as e:
            print(f" Erreur syntaxique: {e}")
            return None
        
        # Transformation et analyse sémantique
        print("\n=== PHASE SÉMANTIQUE ===")
        try:
            transformateur = SemanticTransformer()
            ast_semantique = transformateur.transform(arbre_syntaxique)
            
            if not isinstance(ast_semantique, list):
                ast_semantique = [ast_semantique]
            
            print("✓ Analyse sémantique réussie")
            print("\nAST généré:")
            for i, noeud in enumerate(ast_semantique, 1):
                print(f"  {i}: {noeud}")
            
            print("\n Table des symboles:")
            for var, type_info in transformateur.symbol_table.items():
                print(f"  {var}: {type_info}")
            
            return ast_semantique, transformateur
            
        except Exception as e:
            print(f" Erreur sémantique: {e}")
            return None
        
    except Exception as e:
        print(f" Erreur générale: {e}")
        return None

def creer_fichier_grammaire():
    """Crée le fichier de grammaire s'il n'existe pas"""
    grammaire = """start: (decl | assign | print_stmt | while_stmt | if_stmt)+

// Déclarations
decl: "int" var_list ";"
var_list: CNAME ("," CNAME)*

// Instructions
assign: CNAME "=" expr ";"
print_stmt: "print" "(" expr ")" ";"
while_stmt: "while" "(" condition ")" "{" stmt_list "}"
if_stmt: "if" "(" condition ")" "{" stmt_list "}" ("else" "{" stmt_list "}")?

// Lists d'instructions
stmt_list: (assign | print_stmt | while_stmt | if_stmt)*

// Expressions
?expr: term
    | expr "+" term -> add
    | expr "-" term -> sub

?term: factor
    | term "*" factor -> mult
    | term "/" factor -> div

?factor: NUMBER -> number
    | CNAME -> variable
    | "(" expr ")"

// Conditions
condition: expr COMP_OP expr
COMP_OP: "<" | ">" | "==" | "!=" | "<=" | ">="

// Tokens
%import common.CNAME
%import common.NUMBER
%import common.WS
%ignore WS"""
    
    with open("minipython.lark", "w", encoding="utf-8") as f:
        f.write(grammaire)
    print("✓ Fichier 'minipython.lark' créé")

def main():
    """Fonction principale"""
    print(" ANALYSEUR MINIPYTHON AVEC LARK")
    print("Version: 2.1 - Corrigée pour Lark moderne")
    
    # Demander à l'utilisateur s'il veut saisir du code ou utiliser un exemple
    print("\nChoisissez une option:")
    print("1. Saisir du code MiniPython")
    print("2. Utiliser l'exemple du TP")
    
    choix = input("Votre choix (1 ou 2): ").strip()
    
    if choix == "1":
        code_source = saisie_utilisateur()
        if not code_source.strip():
            print("❌ Aucun code saisi")
            return
    else:
        # Exemple du TP
        code_source = """
        int x;
        x = 0;
        while(x < 3){
            if(x == 1){
                print(x);
            }
            x = x + 1;
        }
        """
        print("\n Utilisation de l'exemple du TP:")
        print(code_source)
    
    # Analyser le code
    resultat = analyser_avec_lark(code_source)
    
    if resultat:
        ast_semantique, transformateur = resultat
        
        # Visualisation AST
        print("\n=== VISUALISATION AST ===")
        visualiser_ast(ast_semantique)
        
        # Code TAC
        print("\n=== CODE INTERMÉDIAIRE TAC ===")
        if transformateur.tac_code:
            for i, ligne in enumerate(transformateur.tac_code, 1):
                print(f"{i:2d}: {ligne}")
        else:
            print("Aucun code TAC généré")
        
        print("\n Analyse terminée avec succès!")
    else:
        print("\n L'analyse a échoué")

if __name__ == "__main__":
    main()