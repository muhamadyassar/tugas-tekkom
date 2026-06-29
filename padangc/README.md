# PadangC — Compiler Mini Berbasis Bahasa Minangkabau

> Compiler mini bahasa pemrograman dengan keyword Bahasa Minang (Minangkabau)

## Deskripsi

**PadangC** adalah compiler mini yang menggunakan keyword Bahasa Minangkabau sebagai bahasa sumber, kemudian menghasilkan kode Python yang dapat langsung dieksekusi.

## Struktur Proyek

```
padangc/
├── src/
│   ├── lexer.py        # Tokenizer / Lexical Analysis
│   ├── ast_nodes.py    # Definisi node AST
│   ├── parser.py       # Recursive Descent Parser
│   ├── semantic.py     # Semantic Analysis
│   ├── optimizer.py    # Code Optimization
│   ├── codegen.py      # Code Generation (target: Python)
│   └── main.py         # Entry point compiler
├── examples/
│   ├── halo.padang        # Program halo dunia
│   └── kalkulator.padang  # Contoh kalkulator
├── docs/
│   └── grammar.md      # Desain grammar (BNF)
└── README.md
```

## Keyword Bahasa PadangC

| Keyword      | Arti Minangkabau    | Fungsi             |
|--------------|---------------------|--------------------|
| `buek`       | buat                | Deklarasi variabel |
| `kalau`      | kalau / jika        | If statement       |
| `indak`      | tidak / kalau tidak | Else statement     |
| `salamo`     | selama              | While loop         |
| `tampuah`    | tampilkan           | Print output       |
| `bana`       | benar / sungguh     | True               |
| `indak bana` | tidak benar         | False              |

## Cara Menjalankan

```bash
# Kompilasi dan jalankan
python src/main.py examples/halo.padang

# Tampilkan AST
python src/main.py examples/kalkulator.padang --ast

# Lihat semua token
python src/main.py examples/halo.padang --tokens

# Simpan output Python ke file
python src/main.py examples/halo.padang --output output/hasil.py
```

## Contoh Program PadangC

```
// Deklarasi variabel
buek x = 10;
buek namo = "Siti";

// Percabangan
kalau (x > 5) {
    tampuah("x gadang");
} indak {
    tampuah("x ketek");
}

// Perulangan
buek i = 0;
salamo (i < 5) {
    tampuah(i);
    i = i + 1;
}

// Nilai boolean
buek aktif = bana;
buek mati  = indak bana;
```

## Pipeline Kompilasi

```
Source Code (.padang)
        ↓
   [LEXER]          → Token List
        ↓
   [PARSER]         → Abstract Syntax Tree (AST)
        ↓
   [SEMANTIC]       → Validasi variabel & tipe
        ↓
   [OPTIMIZER]      → Constant folding, dead code removal
        ↓
   [CODE GEN]       → Python code
        ↓
   Output (.py) + Eksekusi
```

## Dibuat oleh
Nama  : [Nama Mahasiswa]
NIM   : [NIM]
Kelas : [Kelas]
