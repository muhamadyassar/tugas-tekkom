# === Kode hasil kompilasi PadangC ===

a = 15
b = 4
tambah = (a + b)
kurang = (a - b)
kali = (a * b)
bagi = (a / b)
print("=== Kalkulator PadangC ===")
print(tambah)
print(kurang)
print(kali)
print(bagi)
n = 1
print("Angko 1 sampai 10:")
while (n <= 10):
    print(n)
    n = (n + 1)
nilai = 85
if (nilai >= 90):
    print("Predikat: A - Sangaik Rancak")
else:
    if (nilai >= 75):
        print("Predikat: B - Rancak")
    else:
        print("Predikat: C - Cukuik")