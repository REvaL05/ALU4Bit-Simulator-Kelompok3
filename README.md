# ALU 4-bit Simulator — OARKOM Kelompok 3

## 1. Tujuan
Program ini merupakan model simulasi ALU 4-bit untuk empat operasi: ADD, SUB, AND, dan OR. Fokus kontribusi Simulation Engineer adalah implementasi desain usulan shared adder-subtractor, integrasi input-output, dan verifikasi fungsi. Model baseline disertakan sebagai pembanding fungsional.

## 2. Kebutuhan
- Python 3.10 atau lebih baru.
- Tidak memerlukan instalasi package eksternal.
- GUI menggunakan Tkinter (umumnya sudah disertakan pada instalasi Python Windows).

## 3. Menjalankan aplikasi GUI
Buka Command Prompt/Terminal pada folder proyek, lalu jalankan:

```bash
python main.py
```

Masukkan A dan B (0–15), pilih operasi, pilih arsitektur `proposed` atau `baseline`, lalu klik **HITUNG ALU**. Tombol **JALANKAN SELURUH UJI** menjalankan skenario terarah dan pengujian exhaustive.

## 4. Menjalankan pengujian dari terminal

```bash
python test_runner.py
```

Hasil akan disimpan pada:
- `outputs/test_results.csv` — hasil 18 skenario terarah untuk dua arsitektur.
- `outputs/summary.json` — ringkasan skenario terarah dan exhaustive.

## 5. Spesifikasi input-output
- A: operand unsigned 4-bit, rentang 0–15.
- B: operand unsigned 4-bit, rentang 0–15.
- S1S0: 00=ADD, 01=SUB, 10=AND, 11=OR.
- Y: hasil 4-bit; hasil aritmetika dipotong ke 4 bit.
- C: ADD = carry-out; SUB = 1 jika tidak ada borrow dan 0 jika ada borrow; AND/OR = 0.

## 6. Arsitektur usulan
Desain usulan memakai satu ripple-carry adder untuk ADD dan SUB:
- `B' = B XOR SUB`
- `Cin = SUB`
- SUB=0 menghasilkan A+B.
- SUB=1 menghasilkan A+(NOT B)+1.

Unit AND dan OR tetap terpisah. Multiplexer memilih keluaran sesuai S1S0.

## 7. Workload dan data uji
File `data/test_vectors.csv` memuat 18 skenario:
- WL-1 Aritmetika: ADD, SUB, carry, borrow, operand nol, operand sama.
- WL-2 Logika: AND dan OR dengan variasi pola bit.
- WL-3 Campuran & Batas: nilai batas, overflow 4-bit, dan operasi campuran.

Selain 18 skenario terarah, program memeriksa seluruh kombinasi:
`4 operasi × 16 nilai A × 16 nilai B = 1.024 kombinasi per arsitektur`.

## 8. Struktur folder
- `main.py` — GUI simulator.
- `alu_core.py` — implementasi logika ALU dan dua arsitektur.
- `test_runner.py` — pengujian terarah dan exhaustive.
- `config.json` — konfigurasi model.
- `data/test_vectors.csv` — data uji.
- `outputs/` — hasil pengujian.
- `README.md` — petunjuk penggunaan.

## 9. Asumsi dan batas simulasi
- Model menggunakan operand unsigned 4-bit.
- Simulasi berfokus pada fungsi logika dan aliran data, bukan karakteristik listrik transistor.
- Waktu eksekusi Python tidak dipakai sebagai klaim waktu fisik CPU atau latensi perangkat keras.
- Belum memodelkan tegangan, daya dinamis, delay gerbang fisik, teknologi fabrikasi, atau FPGA.
- Hasil C pada SUB mengikuti spesifikasi laporan kelompok: C=1 berarti tidak terjadi borrow.

## 10. Reproduksibilitas / versi
Tidak ada dependensi eksternal. Simpan folder ini sebagai satu arsip versi, atau masukkan ke Git:

```bash
git init
git add .
git commit -m "Implementasi awal simulator ALU 4-bit"
```

Setiap perubahan kode atau data uji sebaiknya disertai pengujian ulang dengan `python test_runner.py`.
