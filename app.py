import streamlit as st
import pandas as pd
import google.generativeai as genai
from PIL import Image
import io
import re
import csv

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="QA Generator", page_icon="🚀", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #FF4B4B;
        color: white;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 QA Test Case Generator")
st.markdown("Ubah urutan screenshot flow aplikasi menjadi Test Case CSV secara instan.")

# --- SIDEBAR: INPUT API KEY MANUAL ---
with st.sidebar:
    st.header("⚙️ Konfigurasi")
    # API Key wajib diisi manual oleh user di sini
    api_key = st.text_input(
        "Masukkan Gemini API Key:", 
        type="password", 
        help="Dapatkan API Key di Google AI Studio (aistudio.google.com)"
    )
    
    if api_key:
        st.success("✅ API Key terisi.")
    else:
        st.info("💡 Silakan masukkan API Key Anda untuk mulai.")
        
    st.divider()
    st.markdown("### Panduan Upload:")
    st.caption("Pastikan nama file gambar berurutan (contoh: 01.png, 02.png) agar AI memahami flow navigasi dengan benar.")

# --- FUNGSI HELPER ---
def sanitize_filename(name):
    """Membersihkan nama file agar valid saat didownload"""
    name = name.replace("FILENAME:", "").strip()
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    name = name.replace(" ", "_")
    if not name.lower().endswith('.csv'):
        name += ".csv"
    return name

def get_working_model():
    """Mencari model Gemini 1.5 yang tersedia"""
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods and '1.5' in m.name:
                return m.name
        return 'gemini-1.5-flash'
    except:
        return 'gemini-1.5-flash'

# --- UI UTAMA: UPLOAD GAMBAR ---
uploaded_files = st.file_uploader(
    "Upload Gambar Screenshot Flow", 
    type=['png', 'jpg', 'jpeg'], 
    accept_multiple_files=True
)

if uploaded_files:
    # Urutkan file berdasarkan nama agar flow tidak terbalik
    uploaded_files = sorted(uploaded_files, key=lambda x: x.name)
    st.success(f"📸 {len(uploaded_files)} gambar siap dianalisa.")
    
    with st.expander("Pratinjau Gambar"):
        cols = st.columns(5)
        for idx, file in enumerate(uploaded_files):
            with cols[idx % 5]:
                st.image(file, caption=file.name, use_container_width=True)

# --- TOMBOL GENERATE ---
if st.button("✨ Generate Test Cases"):
    if not api_key:
        st.error("❌ Mohon masukkan API Key di kolom sidebar terlebih dahulu!")
    elif not uploaded_files:
        st.error("❌ Mohon upload gambar screenshot flow Anda!")
    else:
        try:
            with st.spinner("🤖 Sedang menganalisa urutan flow..."):
                # Konfigurasi AI menggunakan Key dari Input UI
                genai.configure(api_key=api_key)
                model_name = get_working_model()
                model = genai.GenerativeModel(model_name)
                
                # Prompt instruksi QA
                prompt = (
                    "Anda adalah QA Lead berpengalaman. Gambar-gambar ini adalah URUTAN user flow.\n"
                    "Buat daftar Test Case mendetail dalam format CSV menggunakan Bahasa Indonesia.\n\n"
                    "Format Kolom: Summary,Description,Action,Input,Expected Result,Priority\n\n"
                    "ATURAN WAJIB:\n"
                    "1. Baris paling pertama WAJIB berisi: FILENAME: Nama_Fitur.csv\n"
                    "2. Gunakan tanda kutip ganda (\") untuk mengapit SETIAP isi kolom.\n"
                    "3. Gunakan koma (,) sebagai pemisah antar kolom.\n"
                    "4. JANGAN gunakan tanda kutip ganda di dalam teks (gunakan kutip tunggal).\n"
                    "5. Fokus pada navigasi dan validasi detail di setiap langkah.\n"
                    "6. HANYA kirimkan teks FILENAME dan isi CSV murni tanpa penjelasan tambahan."
                )
                
                # Load gambar ke format PIL untuk AI
                contents = [prompt]
                for uploaded_file in uploaded_files:
                    img = Image.open(uploaded_file)
                    contents.append(img)
                
                # Kirim ke Gemini
                response = model.generate_content(contents)
                
                if response.text:
                    all_lines = response.text.strip().split('\n')
                    first_line = all_lines[0]
                    
                    # Ambil nama file dinamis dari respon AI
                    if "FILENAME:" in first_line:
                        output_filename = sanitize_filename(first_line)
                        csv_data = "\n".join(all_lines[1:])
                    else:
                        output_filename = "qa_test_case.csv"
                        csv_data = response.text
                    
                    # Bersihkan dari tag markdown jika ada
                    csv_data = csv_data.replace("```csv", "").replace("```", "").strip()
                    
                    # --- TAMPILAN HASIL ---
                    st.divider()
                    st.subheader(f"📊 Pratinjau Tabel: {output_filename}")
                    
                    try:
                        # Baca data CSV untuk ditampilkan di UI
                        df = pd.read_csv(
                            io.StringIO(csv_data), 
                            quotechar='"', 
                            sep=',', 
                            skipinitialspace=True, 
                            engine='python'
                        )
                        
                        # Tampilkan tabel tanpa angka indeks 0, 1, 2
                        st.dataframe(df, use_container_width=True, hide_index=True)
                        
                        st.success("Test case berhasil dibuat! Silakan unduh file di bawah.")
                        
                        # Tombol Download Hasil
                        st.download_button(
                            label="📥 Download CSV untuk Jira",
                            data=csv_data,
                            file_name=output_filename,
                            mime="text/csv"
                        )
                    except Exception as e:
                        st.warning("Data berhasil dibuat tapi gagal ditampilkan dalam tabel. Anda tetap bisa mendownloadnya.")
                        st.code(csv_data)
                        st.download_button("Download CSV (Raw)", csv_data, output_filename)
                else:
                    st.error("AI tidak memberikan respon. Pastikan API Key benar dan gambar terlihat jelas.")
                    
        except Exception as e:
            st.error(f"Terjadi kesalahan: {str(e)}")

# --- FOOTER ---
st.divider()
st.caption("QA Tool • Built with Streamlit")