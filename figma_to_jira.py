import os
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
import csv
import re

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
IMAGE_FOLDER = os.getenv("IMAGE_FOLDER", "screenshots")

if not GEMINI_API_KEY:
    print("❌ API Key tidak ditemukan!")
    exit()

genai.configure(api_key=GEMINI_API_KEY)

def sanitize_filename(name):
    name = name.replace("FILENAME:", "").strip()
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    name = name.replace(" ", "_")
    if not name.lower().endswith('.csv'):
        name += ".csv"
    return name

def get_working_model():
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods and '1.5' in m.name:
                return genai.GenerativeModel(m.name)
        return genai.GenerativeModel('gemini-1.5-flash')
    except:
        return None

def get_flow_test_cases():
    model = get_working_model()
    if not model: return

    if not os.path.exists(IMAGE_FOLDER):
        print(f"❌ Folder {IMAGE_FOLDER} tidak ditemukan.")
        return

    # Mengambil gambar dan mengurutkannya (01.png, 02.png, dst)
    image_paths = sorted([
        os.path.join(IMAGE_FOLDER, f) for f in os.listdir(IMAGE_FOLDER) 
        if f.lower().endswith(('.png', '.jpg', '.jpeg'))
    ])

    if not image_paths:
        print("❌ Tidak ada gambar ditemukan.")
        return

    print(f"📸 Memproses {len(image_paths)} gambar sebagai urutan flow...")

    # --- PROMPT DIOPTIMALKAN UNTUK NAVIGASI & VALIDASI DETAIL ---
    prompt = (
        "Anda adalah QA Lead. Gambar-gambar ini adalah URUTAN PROSES (User Flow):\n"
        "1. Home Screen\n"
        "2. Navigasi ke Menu Laporan\n"
        "3. Memilih Laporan Lahan\n"
        "4. Melihat Detail Laporan\n\n"
        "Tugas Anda: Buat daftar Test Case (Positif & Negatif) dalam format CSV Bahasa Indonesia.\n\n"
        "KETENTUAN OUTPUT:\n"
        "1. Baris pertama WAJIB: FILENAME: Nama_Fitur_Laporan.csv\n"
        "2. Kolom CSV: Summary,Description,Action,Input,Expected Result,Priority\n"
        "3. Action harus mendetail (contoh: 1. Klik menu A, 2. Pilih B).\n"
        "4. Expected Result harus mencakup validasi data pada Detail Laporan.\n"
        "5. WAJIB gunakan tanda kutip ganda (\") untuk mengapit setiap isi kolom.\n"
        "6. JANGAN gunakan tanda kutip ganda di dalam teks (gunakan kutip tunggal).\n"
        "7. HANYA kirimkan FILENAME dan isi CSV murni."
    )

    contents = [prompt]
    for path in image_paths:
        try:
            contents.append(Image.open(path))
        except Exception as e:
            print(f"⚠️ Gagal muat {path}: {e}")

    try:
        print("📡 Menganalisa Flow & Detail Laporan...")
        response = model.generate_content(contents)
        if not response.text: return

        all_lines = response.text.strip().split('\n')
        
        first_line = all_lines[0]
        if "FILENAME:" in first_line:
            output_file = sanitize_filename(first_line)
            csv_content = "\n".join(all_lines[1:])
        else:
            output_file = "test_case_laporan_lahan.csv"
            csv_content = response.text

        csv_content = csv_content.replace("```csv", "").replace("```", "").strip()

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(csv_content)
            
        print(f"✅ SELESAI! File '{output_file}' telah dibuat berdasarkan urutan gambar.")
        
        try:
            df = pd.read_csv(output_file, quotechar='"', skipinitialspace=True, engine='python')
            print(f"\n--- Preview Test Case: {output_file} ---")
            print(df.head())
        except Exception as e:
            print(f"⚠️ File tersimpan, silakan buka di Excel: {output_file}")

    except Exception as e:
        print(f"❌ Kesalahan: {e}")

if __name__ == "__main__":
    get_flow_test_cases()