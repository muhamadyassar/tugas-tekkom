"""
AST NODES - PadangC Compiler
Definisi semua node untuk Abstract Syntax Tree
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any


# ── Base ─────────────────────────────────────────────────────────────────────
class ASTNode:
    pass


# ── Expressions ──────────────────────────────────────────────────────────────
@dataclass
class NumberLiteral(ASTNode):
    value: float

    def __str__(self):
        return str(self.value)


@dataclass
class StringLiteral(ASTNode):
    value: str

    def __str__(self):
        return f'"{self.value}"'


@dataclass
class BoolLiteral(ASTNode):
    value: bool

    def __str__(self):
        return "bana" if self.value else "indak bana"


@dataclass
class Identifier(ASTNode):
    name: str

    def __str__(self):
        return self.name


@dataclass
class BinaryOp(ASTNode):
    left:  ASTNode
    op:    str
    right: ASTNode

    def __str__(self):
        return f"({self.left} {self.op} {self.right})"


@dataclass
class UnaryOp(ASTNode):
    op:      str
    operand: ASTNode

    def __str__(self):
        return f"({self.op}{self.operand})"


# ── Statements ────────────────────────────────────────────────────────────────
@dataclass
class VarDecl(ASTNode):
    name:  str
    value: ASTNode

    def __str__(self):
        return f"buek {self.name} = {self.value}"


@dataclass
class AssignStmt(ASTNode):
    name:  str
    value: ASTNode

    def __str__(self):
        return f"{self.name} = {self.value}"


@dataclass
class IfStmt(ASTNode):
    condition:   ASTNode
    then_branch: List[ASTNode]
    else_branch: Optional[List[ASTNode]] = None

    def __str__(self):
        return f"kalau ({self.condition}) {{ ... }}"


@dataclass
class WhileStmt(ASTNode):
    condition: ASTNode
    body:      List[ASTNode]

    def __str__(self):
        return f"salamo ({self.condition}) {{ ... }}"


@dataclass
class PrintStmt(ASTNode):
    expression: ASTNode

    def __str__(self):
        return f"tampuah({self.expression})"


@dataclass
class Program(ASTNode):
    statements: List[ASTNode] = field(default_factory=list)


# ── AST Pretty Printer ────────────────────────────────────────────────────────
class ASTPrinter:
    def __init__(self):
        self.indent = 0

    def _pad(self):
        return "  " * self.indent

    def print(self, node: ASTNode):
        if isinstance(node, Program):
            print("Program")
            self.indent += 1
            for s in node.statements:
                self.print(s)
            self.indent -= 1

        elif isinstance(node, VarDecl):
            print(f"{self._pad()}VarDecl: {node.name}")
            self.indent += 1
            self.print(node.value)
            self.indent -= 1

        elif isinstance(node, AssignStmt):
            print(f"{self._pad()}Assign: {node.name}")
            self.indent += 1
            self.print(node.value)
            self.indent -= 1

        elif isinstance(node, IfStmt):
            print(f"{self._pad()}If (kalau):")
            self.indent += 1
            print(f"{self._pad()}Condition:")
            self.indent += 1
            self.print(node.condition)
            self.indent -= 1
            print(f"{self._pad()}Then:")
            self.indent += 1
            for s in node.then_branch:
                self.print(s)
            self.indent -= 1
            if node.else_branch:
                print(f"{self._pad()}Else (indak):")
                self.indent += 1
                for s in node.else_branch:
                    self.print(s)
                self.indent -= 1
            self.indent -= 1

        elif isinstance(node, WhileStmt):
            print(f"{self._pad()}While (salamo):")
            self.indent += 1
            print(f"{self._pad()}Condition:")
            self.indent += 1
            self.print(node.condition)
            self.indent -= 1
            print(f"{self._pad()}Body:")
            self.indent += 1
            for s in node.body:
                self.print(s)
            self.indent -= 1
            self.indent -= 1

        elif isinstance(node, PrintStmt):
            print(f"{self._pad()}Print (tampuah):")
            self.indent += 1
            self.print(node.expression)
            self.indent -= 1

        elif isinstance(node, BinaryOp):
            print(f"{self._pad()}BinaryOp: '{node.op}'")
            self.indent += 1
            self.print(node.left)
            self.print(node.right)
            self.indent -= 1

        elif isinstance(node, UnaryOp):
            print(f"{self._pad()}UnaryOp: '{node.op}'")
            self.indent += 1
            self.print(node.operand)
            self.indent -= 1

        elif isinstance(node, (NumberLiteral, StringLiteral, BoolLiteral, Identifier)):
            print(f"{self._pad()}{type(node).__name__}: {node}")

        else:
            print(f"{self._pad()}Unknown: {node}")
