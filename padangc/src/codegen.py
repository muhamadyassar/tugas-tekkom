"""
CODE GENERATION - PadangC Compiler
Menghasilkan kode Python dari AST nan alah dioptimasi.
Target: Python 3
"""

from ast_nodes import *


class CodeGenerator:
    def __init__(self):
        self.indent = 0
        self.lines  = []

    def _pad(self):
        return "    " * self.indent

    def emit(self, line: str):
        self.lines.append(self._pad() + line)

    def generate(self, node: ASTNode):
        if isinstance(node, Program):
            self.emit("# === Kode hasil kompilasi PadangC ===")
            self.emit("")
            for stmt in node.statements:
                self.generate(stmt)

        elif isinstance(node, VarDecl):
            val = self.gen_expr(node.value)
            self.emit(f"{node.name} = {val}")

        elif isinstance(node, AssignStmt):
            val = self.gen_expr(node.value)
            self.emit(f"{node.name} = {val}")

        elif isinstance(node, PrintStmt):
            val = self.gen_expr(node.expression)
            self.emit(f"print({val})")

        elif isinstance(node, IfStmt):
            cond = self.gen_expr(node.condition)
            self.emit(f"if {cond}:")
            self.indent += 1
            if node.then_branch:
                for s in node.then_branch:
                    self.generate(s)
            else:
                self.emit("pass")
            self.indent -= 1
            if node.else_branch:
                self.emit("else:")
                self.indent += 1
                for s in node.else_branch:
                    self.generate(s)
                self.indent -= 1

        elif isinstance(node, WhileStmt):
            cond = self.gen_expr(node.condition)
            self.emit(f"while {cond}:")
            self.indent += 1
            if node.body:
                for s in node.body:
                    self.generate(s)
            else:
                self.emit("pass")
            self.indent -= 1

        else:
            self.emit(f"# NODE INDAK DIKENAL: {type(node).__name__}")

    def gen_expr(self, node: ASTNode) -> str:
        if isinstance(node, NumberLiteral):
            if isinstance(node.value, float) and node.value.is_integer():
                return str(int(node.value))
            return str(node.value)

        elif isinstance(node, StringLiteral):
            return f'"{node.value}"'

        elif isinstance(node, BoolLiteral):
            return "True" if node.value else "False"

        elif isinstance(node, Identifier):
            return node.name

        elif isinstance(node, BinaryOp):
            left  = self.gen_expr(node.left)
            right = self.gen_expr(node.right)
            return f"({left} {node.op} {right})"

        elif isinstance(node, UnaryOp):
            operand = self.gen_expr(node.operand)
            return f"({node.op}{operand})"

        return "None"

    def get_code(self) -> str:
        return "\n".join(self.lines)


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    sys.path.insert(0, '.')
    from lexer import Lexer
    from parser import Parser
    from optimizer import Optimizer

    code = '''
buek x = 10;
buek y = 20;
buek total = x + y;
tampuah(total);
kalau (total > 25) {
    tampuah("total gadang");
} indak {
    tampuah("total ketek");
}
buek i = 0;
salamo (i < 3) {
    tampuah(i);
    i = i + 1;
}
'''
    tokens = Lexer(code).tokenize()
    ast    = Parser(tokens).parse()
    ast    = Optimizer().optimize(ast)
    cg     = CodeGenerator()
    cg.generate(ast)
    output = cg.get_code()

    print("=== Kode Python nan Dihasilkan ===")
    print(output)
    print("\n=== Hasil Eksekusi ===")
    exec(output)
