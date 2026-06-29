"""
SEMANTIC ANALYSIS - PadangC Compiler
Memeriksa:
- Variabel dipakai sebelum dideklarasi
- Variabel dideklarasi dua kali
- Type checking dasar
"""

from ast_nodes import *


class SemanticError(Exception):
    pass


class SymbolTable:
    def __init__(self):
        # Menyimpan { nama: type_string }
        self.scopes: list[dict] = [{}]

    def enter_scope(self):
        self.scopes.append({})

    def exit_scope(self):
        self.scopes.pop()

    def declare(self, name: str, var_type: str):
        current = self.scopes[-1]
        if name in current:
            raise SemanticError(f"Variabel '{name}' alah dideklarasi di scope ko")
        current[name] = var_type

    def lookup(self, name: str) -> str:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise SemanticError(f"Variabel '{name}' alun dideklarasi")

    def assign(self, name: str, var_type: str):
        for scope in reversed(self.scopes):
            if name in scope:
                scope[name] = var_type
                return
        raise SemanticError(f"Variabel '{name}' alun dideklarasi, gunoan 'buek' dulu")


class SemanticAnalyzer:
    def __init__(self):
        self.symbols = SymbolTable()
        self.errors  = []

    def error(self, msg):
        self.errors.append(f"[Semantic] {msg}")

    def infer_type(self, node: ASTNode) -> str:
        if isinstance(node, NumberLiteral):
            return 'angko'
        elif isinstance(node, StringLiteral):
            return 'kato'
        elif isinstance(node, BoolLiteral):
            return 'bana_indak'
        elif isinstance(node, Identifier):
            try:
                return self.symbols.lookup(node.name)
            except SemanticError as e:
                self.error(str(e))
                return 'indak_tahu'
        elif isinstance(node, BinaryOp):
            lt = self.infer_type(node.left)
            rt = self.infer_type(node.right)
            if node.op in ('+', '-', '*', '/'):
                if lt != 'angko' or rt != 'angko':
                    if node.op == '+' and (lt == 'kato' or rt == 'kato'):
                        return 'kato'  # string concatenation
                    self.error(f"Operator '{node.op}' butuh tipe 'angko', bukan '{lt}' jo '{rt}'")
                # Bug Fix 1: deteksi pembagian dengan nol saat compile time
                if node.op == '/' and isinstance(node.right, NumberLiteral) and node.right.value == 0:
                    self.error("Pambagian jo nol indak diizinkan (division by zero)")
                return 'angko'
            elif node.op in ('==', '!=', '<', '>', '<=', '>='):
                return 'bana_indak'
        elif isinstance(node, UnaryOp):
            t = self.infer_type(node.operand)
            if node.op == '-' and t != 'angko':
                self.error(f"Operator '-' butuh 'angko', bukan '{t}'")
            return 'angko'
        return 'indak_tahu'

    def analyze(self, node: ASTNode):
        if isinstance(node, Program):
            for stmt in node.statements:
                self.analyze(stmt)

        elif isinstance(node, VarDecl):
            var_type = self.infer_type(node.value)
            try:
                self.symbols.declare(node.name, var_type)
            except SemanticError as e:
                self.error(str(e))

        elif isinstance(node, AssignStmt):
            var_type = self.infer_type(node.value)
            try:
                self.symbols.assign(node.name, var_type)
            except SemanticError as e:
                self.error(str(e))

        elif isinstance(node, IfStmt):
            self.infer_type(node.condition)
            self.symbols.enter_scope()
            for s in node.then_branch:
                self.analyze(s)
            self.symbols.exit_scope()
            if node.else_branch:
                self.symbols.enter_scope()
                for s in node.else_branch:
                    self.analyze(s)
                self.symbols.exit_scope()

        elif isinstance(node, WhileStmt):
            self.infer_type(node.condition)
            self.symbols.enter_scope()
            for s in node.body:
                self.analyze(s)
            self.symbols.exit_scope()

        elif isinstance(node, PrintStmt):
            self.infer_type(node.expression)

    def report(self):
        if self.errors:
            print("=== Kasalahan Semantik ===")
            for e in self.errors:
                print(f"  {e}")
            return False
        print("=== Analisis Semantik: Bana (OK) ===")
        return True


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    sys.path.insert(0, '.')
    from lexer import Lexer
    from parser import Parser

    code = '''
buek x = 10;
buek y = 20;
buek total = x + y;
tampuah(total);
tampuah(indakAda);
'''
    tokens = Lexer(code).tokenize()
    ast    = Parser(tokens).parse()
    sa     = SemanticAnalyzer()
    sa.analyze(ast)
    sa.report()
