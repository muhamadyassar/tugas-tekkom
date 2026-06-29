"""
LEXER - PadangC Compiler
Memecah source code menjadi token-token
"""

import re
from enum import Enum, auto


class TokenType(Enum):
    # Literals
    NUMBER     = auto()
    STRING     = auto()
    IDENTIFIER = auto()

    # Keywords Minangkabau
    BUEK       = auto()   # buek (buat variabel)
    KALAU      = auto()   # kalau (if)
    INDAK      = auto()   # indak (else)
    SALAMO     = auto()   # salamo (while)
    TAMPUAH    = auto()   # tampuah (print)
    BANA       = auto()   # bana (true)
    INDAK_BANA = auto()   # indak bana (false)

    # Operators
    PLUS       = auto()   # +
    MINUS      = auto()   # -
    STAR       = auto()   # *
    SLASH      = auto()   # /
    ASSIGN     = auto()   # =
    EQ         = auto()   # ==
    NEQ        = auto()   # !=
    LT         = auto()   # <
    GT         = auto()   # >
    LTE        = auto()   # <=
    GTE        = auto()   # >=

    # Delimiters
    LPAREN     = auto()   # (
    RPAREN     = auto()   # )
    LBRACE     = auto()   # {
    RBRACE     = auto()   # }
    SEMICOLON  = auto()   # ;

    EOF        = auto()


KEYWORDS = {
    'buek':    TokenType.BUEK,
    'kalau':   TokenType.KALAU,
    'indak':   TokenType.INDAK,
    'salamo':  TokenType.SALAMO,
    'tampuah': TokenType.TAMPUAH,
    'bana':    TokenType.BANA,
}

# "indak bana" ditangani di tokenizer sebagai dua token berurutan


class Token:
    def __init__(self, type: TokenType, value, line: int):
        self.type  = type
        self.value = value
        self.line  = line

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, line={self.line})"


class LexerError(Exception):
    pass


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos    = 0
        self.line   = 1
        self.tokens = []

    def error(self, msg):
        raise LexerError(f"[Lexer] Baris {self.line}: {msg}")

    def peek(self, offset=0):
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else '\0'

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
        return ch

    def match(self, expected):
        if self.pos < len(self.source) and self.source[self.pos] == expected:
            self.advance()
            return True
        return False

    def skip_whitespace_and_comments(self):
        while self.pos < len(self.source):
            ch = self.peek()
            if ch in ' \t\r\n':
                self.advance()
            elif ch == '/' and self.peek(1) == '/':
                while self.pos < len(self.source) and self.peek() != '\n':
                    self.advance()
            else:
                break

    def read_number(self):
        start = self.pos
        while self.peek().isdigit():
            self.advance()
        if self.peek() == '.' and self.peek(1).isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()
        raw = self.source[start:self.pos]
        return float(raw) if '.' in raw else int(raw)

    def read_string(self):
        self.advance()  # skip opening "
        chars = []
        while self.pos < len(self.source) and self.peek() != '"':
            if self.peek() == '\n':
                self.error("String indak buliah multi-baris")
            chars.append(self.advance())
        if self.pos >= len(self.source):
            self.error("String indak ditutup")
        self.advance()  # skip closing "
        return ''.join(chars)

    def read_identifier(self):
        start = self.pos
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()
        return self.source[start:self.pos]

    def tokenize(self):
        while True:
            self.skip_whitespace_and_comments()
            if self.pos >= len(self.source):
                self.tokens.append(Token(TokenType.EOF, None, self.line))
                break

            line = self.line
            ch   = self.peek()

            # Number
            if ch.isdigit():
                val = self.read_number()
                self.tokens.append(Token(TokenType.NUMBER, val, line))

            # String
            elif ch == '"':
                val = self.read_string()
                self.tokens.append(Token(TokenType.STRING, val, line))

            # Identifier / keyword
            elif ch.isalpha() or ch == '_':
                word = self.read_identifier()
                ttype = KEYWORDS.get(word, TokenType.IDENTIFIER)

                # Tangani "indak bana" (false) sebagai token khusus
                if ttype == TokenType.INDAK:
                    # Cek apakah diikuti "bana" setelah spasi/tab (satu baris saja)
                    # Bug Fix 2: hanya skip spasi dan tab, TIDAK newline,
                    # agar 'indak' di akhir baris tetap dibaca sebagai keyword else
                    tmp = self.pos
                    while tmp < len(self.source) and self.source[tmp] in ' \t':
                        tmp += 1
                    # Cek kata berikutnya
                    end = tmp
                    while end < len(self.source) and (self.source[end].isalnum() or self.source[end] == '_'):
                        end += 1
                    next_word = self.source[tmp:end]
                    if next_word == 'bana':
                        # Konsumsi spasi dan "bana"
                        self.pos = end
                        self.tokens.append(Token(TokenType.INDAK_BANA, 'indak bana', line))
                    else:
                        self.tokens.append(Token(TokenType.INDAK, word, line))
                else:
                    self.tokens.append(Token(ttype, word, line))

            # Two-char operators
            elif ch == '=' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.EQ, '==', line))
            elif ch == '!' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.NEQ, '!=', line))
            elif ch == '<' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.LTE, '<=', line))
            elif ch == '>' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.GTE, '>=', line))

            # Single-char
            elif ch == '=': self.advance(); self.tokens.append(Token(TokenType.ASSIGN,    '=', line))
            elif ch == '<': self.advance(); self.tokens.append(Token(TokenType.LT,        '<', line))
            elif ch == '>': self.advance(); self.tokens.append(Token(TokenType.GT,        '>', line))
            elif ch == '+': self.advance(); self.tokens.append(Token(TokenType.PLUS,      '+', line))
            elif ch == '-': self.advance(); self.tokens.append(Token(TokenType.MINUS,     '-', line))
            elif ch == '*': self.advance(); self.tokens.append(Token(TokenType.STAR,      '*', line))
            elif ch == '/': self.advance(); self.tokens.append(Token(TokenType.SLASH,     '/', line))
            elif ch == '(': self.advance(); self.tokens.append(Token(TokenType.LPAREN,   '(', line))
            elif ch == ')': self.advance(); self.tokens.append(Token(TokenType.RPAREN,   ')', line))
            elif ch == '{': self.advance(); self.tokens.append(Token(TokenType.LBRACE,   '{', line))
            elif ch == '}': self.advance(); self.tokens.append(Token(TokenType.RBRACE,   '}', line))
            elif ch == ';': self.advance(); self.tokens.append(Token(TokenType.SEMICOLON, ';', line))
            else:
                self.error(f"Karakter indak dikenal: '{ch}'")

        return self.tokens


# ── Quick test ──────────────────────────────────────────────────────────────
if __name__ == '__main__':
    code = '''
buek x = 10;
buek y = 20;
tampuah(x + y);
kalau (x < y) {
    tampuah("x labiah ketek");
} indak {
    tampuah("x labiah gadang");
}
buek aktif = bana;
buek mati  = indak bana;
'''
    lexer = Lexer(code)
    for tok in lexer.tokenize():
        print(tok)
