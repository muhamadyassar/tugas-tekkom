# Grammar Bahasa PadangC

## Deskripsi
PadangC adolah bahasa pemrograman mini babasis Bahasa Minangkabau nan mandukuang:
- Deklarasi variabel
- Ekspresi aritmatika
- Percabangan (kalau-indak)
- Perulangan (salamo)
- Fungsi catok (tampuah)

## Keyword
| Keyword PadangC | Arti Minang       | Fungsi               |
|-----------------|-------------------|----------------------|
| `buek`          | buat              | Deklarasi variabel   |
| `kalau`         | kalau / jika      | if                   |
| `indak`         | tidak / kalau tidak | else               |
| `salamo`        | selama            | while                |
| `tampuah`       | tampilkan         | print                |
| `bana`          | benar / sungguh   | true                 |
| `indak bana`    | tidak benar       | false                |

## Grammar (BNF/EBNF)

```
program        ::= statement*

statement      ::= var_decl
                 | assign_stmt
                 | if_stmt
                 | while_stmt
                 | print_stmt

var_decl       ::= 'buek' IDENTIFIER '=' expression ';'

assign_stmt    ::= IDENTIFIER '=' expression ';'

if_stmt        ::= 'kalau' '(' expression ')' '{' statement* '}'
                   ( 'indak' '{' statement* '}' )?

while_stmt     ::= 'salamo' '(' expression ')' '{' statement* '}'

print_stmt     ::= 'tampuah' '(' expression ')' ';'

expression     ::= comparison

comparison     ::= addition ( ('==' | '!=' | '<' | '>' | '<=' | '>=') addition )*

addition       ::= multiplication ( ('+' | '-') multiplication )*

multiplication ::= unary ( ('*' | '/') unary )*

unary          ::= '-' unary | primary

primary        ::= NUMBER | STRING | IDENTIFIER | 'bana' | 'indak bana'
                 | '(' expression ')'

IDENTIFIER     ::= [a-zA-Z_][a-zA-Z0-9_]*
NUMBER         ::= [0-9]+ ('.' [0-9]+)?
STRING         ::= '"' [^"]* '"'
```

## Contoh Program PadangC

```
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
salamo (i < 5) {
    tampuah(i);
    i = i + 1;
}
```
