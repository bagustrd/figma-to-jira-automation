
---

# 🚀 QA Test Case Generator (Streamlit Version)

Aplikasi web berbasis AI yang menggunakan **Google Gemini 1.5 Flash** untuk menganalisis urutan tangkapan layar (*screenshots*) user flow dan secara otomatis mengubahnya menjadi daftar **Test Case** mendetail dalam format **CSV** (siap diimpor ke Jira, Zephyr, atau TestRail).

## ✨ Fitur Utama
- **Antarmuka Web Interaktif**: Menggunakan Streamlit untuk pengalaman upload yang lebih mudah.
- **Analisis Gambar Multimodal**: AI memahami konteks urutan flow berdasarkan urutan nama file gambar yang diunggah.
- **Pratinjau Tabel Instan**: Lihat hasil Test Case langsung di browser sebelum mengunduhnya.
- **Download CSV Sekali Klik**: Hasil analisis dapat diunduh dalam format CSV dengan penamaan file otomatis.
- **Keamanan API Key**: Input API Key dilakukan secara manual melalui sidebar aplikasi (tidak tersimpan di script).

## 📋 Prasyarat
- Python 3.9 atau versi lebih baru.
- Google Gemini API Key (Dapatkan gratis di [Google AI Studio](https://aistudio.google.com/)).

## 🛠️ Instalasi

1. **Clone atau Copy folder project ini** ke komputer Anda.
2. **Instal library yang dibutuhkan** dengan menjalankan perintah berikut di terminal:
   ```bash
   pip install streamlit pandas google-generativeai Pillow
   ```

## 🚀 Cara Menjalankan

1. Buka terminal/command prompt di folder project.
2. Jalankan perintah berikut:
   ```bash
   python -m streamlit run app.py
   ```
   *(Ganti `app.py` dengan nama file Python Anda)*.
3. Browser akan terbuka secara otomatis di alamat `http://localhost:8501`.

## 📖 Panduan Penggunaan

1. **Input API Key**: Masukkan Gemini API Key Anda pada kolom di sidebar sebelah kiri.
2. **Upload Screenshots**: 
   - Klik tombol upload atau drag-and-drop file gambar.
   - **Penting**: Pastikan nama file berurutan (misal: `01_login.png`, `02_dashboard.png`, `03_create_report.png`) agar AI memahami alur navigasi dengan benar.
3. **Generate**: Klik tombol **"✨ Generate Test Cases"**.
4. **Review & Download**: 
   - Periksa hasil pada tabel pratinjau.
   - Klik tombol **"📥 Download CSV untuk Jira"** untuk menyimpan hasilnya.

## 📁 Struktur Project
```text
📦 Project_QA_Gemini
 ┣ 📜 app.py               # Script utama (Streamlit App)
 ┣ 📜 requirements.txt     # Daftar library
 ┗ 📜 README.md            # Panduan penggunaan
```

## 📝 Format Kolom CSV
Hasil CSV mencakup kolom-kolom standar industri:
- `Summary`: Judul singkat test case.
- `Description`: Deskripsi tujuan pengujian.
- `Action`: Langkah-langkah detail.
- `Input`: Data yang perlu diinput (jika ada).
- `Expected Result`: Hasil yang diharapkan.
- `Priority`: Tingkat kepentingan (High/Medium/Low).

---

**Author**: QA Team
**Tech Stack**: Python, Streamlit

---

### Tips untuk file `requirements.txt`:
Jika Anda ingin menyertakan file `requirements.txt`, isi dengan:
```text
streamlit
pandas
google-generativeai
Pillow
```