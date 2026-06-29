"""
CODE OPTIMIZATION - PadangC Compiler
Teknik optimasi:
1. Constant Folding  - hitung ekspresi konstan saat compile time
2. Dead Code Removal - hapus kode yang tidak pernah dieksekusi
"""

from ast_nodes import *


class Optimizer:
    def __init__(self):
        self.optimizations = []

    def log(self, msg):
        self.optimizations.append(msg)

    # ── Constant Folding ──────────────────────────────────────────────────────
    def fold(self, node: ASTNode) -> ASTNode:
        """Sederhanakan ekspresi yang nilainyo alah diketahui saat compile."""
        if isinstance(node, BinaryOp):
            left  = self.fold(node.left)
            right = self.fold(node.right)

            # Kedua sisi literal angko → hitung langsuang
            if isinstance(left, NumberLiteral) and isinstance(right, NumberLiteral):
                lv, rv = left.value, right.value
                result = None
                if   node.op == '+':              result = lv + rv
                elif node.op == '-':              result = lv - rv
                elif node.op == '*':              result = lv * rv
                elif node.op == '/' and rv != 0: result = lv / rv
                elif node.op == '==': return BoolLiteral(lv == rv)
                elif node.op == '!=': return BoolLiteral(lv != rv)
                elif node.op == '<':  return BoolLiteral(lv <  rv)
                elif node.op == '>':  return BoolLiteral(lv >  rv)
                elif node.op == '<=': return BoolLiteral(lv <= rv)
                elif node.op == '>=': return BoolLiteral(lv >= rv)

                if result is not None:
                    self.log(f"Constant Folding: {lv} {node.op} {rv} → {result}")
                    return NumberLiteral(value=result)

            return BinaryOp(left=left, op=node.op, right=right)

        elif isinstance(node, UnaryOp):
            operand = self.fold(node.operand)
            if node.op == '-' and isinstance(operand, NumberLiteral):
                self.log(f"Constant Folding: -{operand.value} → {-operand.value}")
                return NumberLiteral(value=-operand.value)
            return UnaryOp(op=node.op, operand=operand)

        return node

    # ── Dead Code Removal ─────────────────────────────────────────────────────
    def remove_dead_code(self, stmts: list) -> list:
        """Hapus branch nan indak mungkin dieksekusi."""
        result = []
        for stmt in stmts:
            if isinstance(stmt, IfStmt):
                cond = self.fold(stmt.condition)
                if isinstance(cond, BoolLiteral):
                    if cond.value:
                        self.log("Dead Code: blok 'indak' dihapus (kondisi selalu bana)")
                        result.extend(self.remove_dead_code(stmt.then_branch))
                    else:
                        if stmt.else_branch:
                            self.log("Dead Code: blok 'kalau' dihapus (kondisi selalu indak bana)")
                            result.extend(self.remove_dead_code(stmt.else_branch))
                        # else: saluruah if dihapus
                else:
                    result.append(IfStmt(
                        condition   = cond,
                        then_branch = self.remove_dead_code(stmt.then_branch),
                        else_branch = self.remove_dead_code(stmt.else_branch) if stmt.else_branch else None
                    ))
            elif isinstance(stmt, WhileStmt):
                cond = self.fold(stmt.condition)
                if isinstance(cond, BoolLiteral) and not cond.value:
                    self.log("Dead Code: loop 'salamo' dihapus (kondisi selalu indak bana)")
                else:
                    result.append(WhileStmt(
                        condition = cond,
                        body      = self.remove_dead_code(stmt.body)
                    ))
            elif isinstance(stmt, VarDecl):
                result.append(VarDecl(name=stmt.name, value=self.fold(stmt.value)))
            elif isinstance(stmt, AssignStmt):
                result.append(AssignStmt(name=stmt.name, value=self.fold(stmt.value)))
            elif isinstance(stmt, PrintStmt):
                result.append(PrintStmt(expression=self.fold(stmt.expression)))
            else:
                result.append(stmt)
        return result

    def optimize(self, program: Program) -> Program:
        optimized = self.remove_dead_code(program.statements)
        return Program(statements=optimized)

    def report(self):
        if self.optimizations:
            print("=== Optimasi nan Dilakukan ===")
            for o in self.optimizations:
                print(f"  ✓ {o}")
        else:
            print("=== Indak ado optimasi nan diterapkan ===")


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    sys.path.insert(0, '.')
    from lexer import Lexer
    from parser import Parser

    code = '''
buek x = 3 + 4 * 2;
buek y = 10 - 2;
kalau (indak bana) {
    tampuah("ko indak akan dijalankan");
} indak {
    tampuah("ko nan jalan");
}
tampuah(x + y);
'''
    tokens = Lexer(code).tokenize()
    ast    = Parser(tokens).parse()
    opt    = Optimizer()
    ast2   = opt.optimize(ast)
    opt.report()
    print()
    from ast_nodes import ASTPrinter
    ASTPrinter().print(ast2)
