"""
PADANGC COMPILER - Entry Point
Compiler mini berbasis Bahasa Minangkabau

Panggunoan:
    python main.py <file.padang>
    python main.py <file.padang> --ast
    python main.py <file.padang> --tokens
    python main.py <file.padang> --output hasil.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from lexer     import Lexer,     LexerError
from parser    import Parser,    ParseError
from semantic  import SemanticAnalyzer, SemanticError
from optimizer import Optimizer
from codegen   import CodeGenerator
from ast_nodes import ASTPrinter


BANNER = """
╔══════════════════════════════════════╗
║       PadangC Compiler v1.0          ║
║   Compiler Mini Bahasa Minangkabau   ║
╚══════════════════════════════════════╝
"""


def compile_file(source_path: str, show_ast=False, output_path=None, run=True):
    print(BANNER)

    # ── 1. Baco source ────────────────────────────────────────────────────────
    try:
        with open(source_path, 'r', encoding='utf-8') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"[Salah] File indak ditemukan: {source_path}")
        sys.exit(1)

    print(f"[1/5] Mambaco file: {source_path}")
    print(f"      {source.count(chr(10))+1} baris, {len(source)} karakter\n")

    # ── 2. Lexer ──────────────────────────────────────────────────────────────
    print("[2/5] Lexer - Tokenisasi...")
    try:
        lexer  = Lexer(source)
        tokens = lexer.tokenize()
        visible = [t for t in tokens if t.type.name != 'EOF']
        print(f"      {len(visible)} token dihasilkan")
        if '--tokens' in sys.argv:
            for t in visible:
                print(f"      {t}")
    except LexerError as e:
        print(f"\n{e}")
        sys.exit(1)

    # ── 3. Parser → AST ───────────────────────────────────────────────────────
    print("\n[3/5] Parser - Mambangun AST...")
    try:
        parser = Parser(tokens)
        ast    = parser.parse()
        print("      AST barasil dibangun")
    except ParseError as e:
        print(f"\n{e}")
        sys.exit(1)

    if show_ast:
        print("\n--- Abstract Syntax Tree ---")
        ASTPrinter().print(ast)
        print()

    # ── 4. Semantic Analysis ──────────────────────────────────────────────────
    print("\n[4/5] Analisis Semantik...")
    sa = SemanticAnalyzer()
    sa.analyze(ast)
    ok = sa.report()
    if not ok:
        print("      Kompilasi dihantikan dek ado kasalahan semantik.")
        sys.exit(1)

    # ── 4b. Optimization ──────────────────────────────────────────────────────
    print("\n[4b]  Optimasi Kode...")
    optimizer = Optimizer()
    ast       = optimizer.optimize(ast)
    optimizer.report()

    # ── 5. Code Generation ────────────────────────────────────────────────────
    print("\n[5/5] Generasi Kode Python...")
    cg = CodeGenerator()
    cg.generate(ast)
    python_code = cg.get_code()
    print("      Kode Python barasil digenerate")

    # ── Output ────────────────────────────────────────────────────────────────
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(python_code)
        print(f"\n[Output] Kode disimpan ka: {output_path}")
    else:
        out_name = source_path.replace('.padang', '.py')
        with open(out_name, 'w', encoding='utf-8') as f:
            f.write(python_code)
        print(f"\n[Output] Kode disimpan ka: {out_name}")

    # ── Eksekusi ──────────────────────────────────────────────────────────────
    if run:
        print("\n=== Hasil Eksekusi Program ===")
        exec(python_code, {})
        print("==============================")

    print("\n✓ Kompilasi salasai!")


def compile_string(source: str, show_ast=False) -> str:
    """Kompilasi dari string, return kode Python."""
    tokens = Lexer(source).tokenize()
    ast    = Parser(tokens).parse()
    sa     = SemanticAnalyzer()
    sa.analyze(ast)
    if sa.errors:
        raise SemanticError("\n".join(sa.errors))
    ast = Optimizer().optimize(ast)
    cg  = CodeGenerator()
    cg.generate(ast)
    return cg.get_code()


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]

    if not args:
        print("Panggunoan : python main.py <file.padang> [--ast] [--tokens]")
        print("Contoh     : python main.py ../examples/halo.padang --ast")
        sys.exit(0)

    source_file = args[0]
    show_ast    = '--ast' in sys.argv
    out_arg     = next((sys.argv[i+1] for i, a in enumerate(sys.argv) if a == '--output'), None)

    compile_file(source_file, show_ast=show_ast, output_path=out_arg)
