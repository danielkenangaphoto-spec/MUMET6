import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from streamlit_js_eval import get_geolocation

# Judul aplikasi
st.set_page_config(page_title="Monitoring Kualitas Air", layout="centered")
st.title("🌊 Monitoring Kualitas Air - Si Tirta")

# --- AUTENTIKASI GOOGLE SHEET ---
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_dict(
    st.secrets["textkey"], scope
)
client = gspread.authorize(creds)

# Ganti dengan nama Spreadsheet kamu
SHEET_NAME = "MonitoringAir"
sheet = client.open(SHEET_NAME).sheet1

# --- FORM INPUT ---
st.header("Input Data Kualitas Air")

with st.form("data_air_form", clear_on_submit=True):
    ph = st.text_input("pH Air")
    tds = st.text_input("TDS (ppm)")
    suhu = st.text_input("Suhu (°C)")
    kekeruhan = st.text_input("Kekeruhan (NTU)")
    konduktivitas = st.text_input("Konduktivitas (µS/cm)")

    # tombol untuk ambil lokasi otomatis
    loc_button = st.form_submit_button("📍 Ambil Koordinat Otomatis")
    latitude, longitude = None, None
    if loc_button:
        loc = get_geolocation()
        if loc:
            latitude, longitude = loc["coords"]["latitude"], loc["coords"]["longitude"]
            st.success(f"Koordinat terdeteksi: {latitude}, {longitude}")
        else:
            st.error("Tidak dapat mengambil koordinat.")

    # Submit data ke Google Sheet
    submit_button = st.form_submit_button("✅ Simpan Data")

    if submit_button:
        if not all([ph, tds, suhu, kekeruhan, konduktivitas]):
            st.warning("Harap isi semua parameter kualitas air!")
        else:
            waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            data = [waktu, ph, tds, suhu, kekeruhan, konduktivitas, latitude, longitude]
            sheet.append_row(data)
            st.success("Data berhasil disimpan ke Google Sheets ✅")

# --- TAMPILKAN DATA TERAKHIR ---
st.header("📊 Data Terakhir")
try:
    rows = sheet.get_all_values()
    if len(rows) > 1:
        st.write("Data terbaru:")
        st.table([rows[-1]])
    else:
        st.info("Belum ada data yang tersimpan.")
except Exception as e:
    st.error(f"Gagal mengambil data: {e}")
