"""
PARSER - PadangC Compiler
Mengubah token list menjadi Abstract Syntax Tree (AST)
Menggunakan Recursive Descent Parsing
"""

from lexer import Lexer, Token, TokenType
from ast_nodes import *


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos    = 0

    # ── Helpers ───────────────────────────────────────────────────────────────
    def current(self) -> Token:
        return self.tokens[self.pos]

    def peek(self, offset=1) -> Token:
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else self.tokens[-1]

    def check(self, *types) -> bool:
        return self.current().type in types

    def advance(self) -> Token:
        tok = self.current()
        if tok.type != TokenType.EOF:
            self.pos += 1
        return tok

    def expect(self, ttype: TokenType, msg: str = "") -> Token:
        if self.current().type == ttype:
            return self.advance()
        tok = self.current()
        raise ParseError(
            f"[Parser] Baris {tok.line}: "
            f"Diharapkan {ttype.name}, tapi katamuan '{tok.value}'. {msg}"
        )

    # ── Program ───────────────────────────────────────────────────────────────
    def parse(self) -> Program:
        stmts = []
        while not self.check(TokenType.EOF):
            stmts.append(self.statement())
        return Program(statements=stmts)

    # ── Statements ────────────────────────────────────────────────────────────
    def statement(self) -> ASTNode:
        t = self.current().type

        if t == TokenType.BUEK:
            return self.var_decl()
        elif t == TokenType.KALAU:
            return self.if_stmt()
        elif t == TokenType.SALAMO:
            return self.while_stmt()
        elif t == TokenType.TAMPUAH:
            return self.print_stmt()
        elif t == TokenType.IDENTIFIER:
            return self.assign_stmt()
        else:
            tok = self.current()
            raise ParseError(
                f"[Parser] Baris {tok.line}: Pernyataan indak dikenal '{tok.value}'"
            )

    def var_decl(self) -> VarDecl:
        self.expect(TokenType.BUEK)
        name = self.expect(TokenType.IDENTIFIER, "Namo variabel diperlukan").value
        self.expect(TokenType.ASSIGN, "Diharapkan '=' sasudah namo variabel")
        value = self.expression()
        self.expect(TokenType.SEMICOLON, "Diharapkan ';' di akhir pernyataan")
        return VarDecl(name=name, value=value)

    def assign_stmt(self) -> AssignStmt:
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN, "Diharapkan '=' untuak assignment")
        value = self.expression()
        self.expect(TokenType.SEMICOLON, "Diharapkan ';' di akhir pernyataan")
        return AssignStmt(name=name, value=value)

    def if_stmt(self) -> IfStmt:
        self.expect(TokenType.KALAU)
        self.expect(TokenType.LPAREN, "Diharapkan '(' sasudah 'kalau'")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Diharapkan ')'")
        self.expect(TokenType.LBRACE, "Diharapkan '{'")
        then_branch = self.block()
        self.expect(TokenType.RBRACE, "Diharapkan '}'")

        else_branch = None
        if self.check(TokenType.INDAK):
            self.advance()
            self.expect(TokenType.LBRACE, "Diharapkan '{' sasudah 'indak'")
            else_branch = self.block()
            self.expect(TokenType.RBRACE, "Diharapkan '}'")

        return IfStmt(condition=cond, then_branch=then_branch, else_branch=else_branch)

    def while_stmt(self) -> WhileStmt:
        self.expect(TokenType.SALAMO)
        self.expect(TokenType.LPAREN, "Diharapkan '(' sasudah 'salamo'")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Diharapkan ')'")
        self.expect(TokenType.LBRACE, "Diharapkan '{'")
        body = self.block()
        self.expect(TokenType.RBRACE, "Diharapkan '}'")
        return WhileStmt(condition=cond, body=body)

    def print_stmt(self) -> PrintStmt:
        self.expect(TokenType.TAMPUAH)
        self.expect(TokenType.LPAREN, "Diharapkan '(' sasudah 'tampuah'")
        expr = self.expression()
        self.expect(TokenType.RPAREN, "Diharapkan ')'")
        self.expect(TokenType.SEMICOLON, "Diharapkan ';'")
        return PrintStmt(expression=expr)

    def block(self) -> list:
        stmts = []
        while not self.check(TokenType.RBRACE, TokenType.EOF):
            stmts.append(self.statement())
        return stmts

    # ── Expressions (Recursive Descent) ──────────────────────────────────────
    def expression(self) -> ASTNode:
        return self.comparison()

    def comparison(self) -> ASTNode:
        left = self.addition()
        while self.check(TokenType.EQ, TokenType.NEQ,
                         TokenType.LT, TokenType.GT,
                         TokenType.LTE, TokenType.GTE):
            op    = self.advance().value
            right = self.addition()
            left  = BinaryOp(left=left, op=op, right=right)
        return left

    def addition(self) -> ASTNode:
        left = self.multiplication()
        while self.check(TokenType.PLUS, TokenType.MINUS):
            op    = self.advance().value
            right = self.multiplication()
            left  = BinaryOp(left=left, op=op, right=right)
        return left

    def multiplication(self) -> ASTNode:
        left = self.unary()
        while self.check(TokenType.STAR, TokenType.SLASH):
            op    = self.advance().value
            right = self.unary()
            left  = BinaryOp(left=left, op=op, right=right)
        return left

    def unary(self) -> ASTNode:
        if self.check(TokenType.MINUS):
            op      = self.advance().value
            operand = self.unary()
            return UnaryOp(op=op, operand=operand)
        return self.primary()

    def primary(self) -> ASTNode:
        tok = self.current()

        if tok.type == TokenType.NUMBER:
            self.advance()
            return NumberLiteral(value=tok.value)

        elif tok.type == TokenType.STRING:
            self.advance()
            return StringLiteral(value=tok.value)

        elif tok.type == TokenType.BANA:
            self.advance()
            return BoolLiteral(value=True)

        elif tok.type == TokenType.INDAK_BANA:
            self.advance()
            return BoolLiteral(value=False)

        elif tok.type == TokenType.IDENTIFIER:
            self.advance()
            return Identifier(name=tok.value)

        elif tok.type == TokenType.LPAREN:
            self.advance()
            expr = self.expression()
            self.expect(TokenType.RPAREN, "Diharapkan ')' sasudah ekspresi")
            return expr

        else:
            raise ParseError(
                f"[Parser] Baris {tok.line}: Ekspresi indak valid '{tok.value}'"
            )


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    from ast_nodes import ASTPrinter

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
    ASTPrinter().print(ast)
