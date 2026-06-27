# 🧬 NanoNucleid Analyzer Dashboard

[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blueviolet)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Framework-Streamlit-FF4B4B)](https://streamlit.io/)
[![UI Theme](https://img.shields.io/badge/Theme-Cosmic%20Glassmorphism-9A4BFF)](https://github.com)

**NanoNucleid Analyzer** adalah platform analitik bioinformatika berbasis web interaktif yang dirancang untuk memproses, mengekstrak metrik, dan memvisualisasikan data sekuens asam nukleat (DNA) secara cepat dan intuitif. 

Dengan mengusung tema visual futuristik **Cosmic Glassmorphism** (perpaduan warna ungu antariksa gelap dengan aksen *neon cyan*), aplikasi ini mengubah baris string nukleotida mentah yang kaku dari file standar industri (**FASTA/FASTQ**) menjadi *dashboard* informasi yang kaya akan konteks biologis.

---

## 🚀 Fitur Utama

*   **Multi-Format DNA Parser:** Deteksi otomatis dan ekstraksi sekuens dari file format `.fasta`, `.fa`, `.fastq`, dan `.fq`, termasuk pelacakan karakter basa ambigu (N).
*   **Kalkulator Metrik Genomik Instan:** Menghitung panjang sekuens (*base pairs*), persentase total *GC/AT Content*, serta indeks asimetri untai (*GC/AT Skew*) presisi tinggi.
*   **Dot Plot Start Codon (ATG) Interaktif:** Visualisasi spasial berbasis Plotly untuk memetakan koordinat posisi kodon inisiasi lintas 3 *Reading Frame* (RF 1, RF 2, RF 3) guna mempermudah skrining daerah pengodean protein potensial.
*   **Leaderboard & Ringkasan Statistik:** Menyajikan peringkat *Top 3 Sequences* dengan kadar GC tertinggi serta deskripsi statistik nilai ekstrem (Min, Max, Mean panjang sekuens).
*   **Data Export Ready:** Integrasi tombol unduh untuk mengekspor seluruh tabel metrik komputasi Pandas ke dalam format `.csv` demi analisis statistik lanjutan (R/SPSS/Jamovi).

---

## 🛠️ Teknologi yang Digunakan

*   **Bahasa Pemrograman:** Python 3.x
*   **Framework Antarmuka:** Streamlit
*   **Manipulasi Data:** Pandas, NumPy
*   **Visualisasi Data:** Plotly Graph Objects / Express

---

## 💻 Panduan Instalasi Lokal

Ikuti langkah berikut untuk menjalankan proyek ini di komputer lokal Anda:

1. **Clone Repositori**
   ```bash
   git clone [https://github.com/yafitsmubaraktech/Proyek-UAS-Struktur-Data-Bioinformatika.git](https://github.com/yafitsmubaraktech/Proyek-UAS-Struktur-Data-Bioinformatika.git)
   cd Proyek-UAS-Struktur-Data-Bioinformatika

   Buat & Aktifkan Virtual Environment (Opsional tapi Direkomendasikan)

Bash
python -m venv .venv
# Untuk Windows:
.venv\Scripts\activate
# Untuk Mac/Linux:
source .venv/bin/activate
Instal Dependensi
Pastikan Anda sudah membuat file requirements.txt yang berisi streamlit, pandas, dan plotly, lalu jalankan:

Bash
pip install -r requirements.txt
Jalankan Aplikasi

Bash
streamlit run app.py
