"""
Konstanta dan pemetaan nama komoditas untuk Food Price Intelligence System.
Wilayah Fokus: Provinsi Jawa Timur.
10 Komoditas Strategis:
1. Beras
2. Bawang Merah
3. Bawang Putih
4. Cabai Merah
5. Cabai Rawit
6. Daging Ayam
7. Daging Sapi
8. Gula Pasir
9. Minyak Goreng
10. Telur Ayam
"""

KOMODITAS_VALID = [
    "Bawang Merah",
    "Bawang Putih",
    "Beras Kualitas Medium I",
    "Cabai Merah",
    "Cabai Rawit",
    "Daging Ayam Ras Segar",
    "Daging Sapi Kualitas I",
    "Minyak Goreng Kemasan Bermerk 1",
    "Gula Pasir Kualitas Premium",
    "Telur Ayam Ras Segar",
]

# Pemetaan variasi nama/penulisan dataset PIHPS ke nama standar
KOMODITAS_MAP = {
    # Beras
    "beras": "Beras Kualitas Medium I",
    "beras premium": "Beras Kualitas Medium I",
    "beras medium": "Beras Kualitas Medium I",
    "beras kualitas medium i": "Beras Kualitas Medium I",
    "beras kualitas medium 1": "Beras Kualitas Medium I",
    "beras kualitas super i": "Beras Kualitas Medium I",
    "beras kualitas super 1": "Beras Kualitas Medium I",
    "beras kualitas bawah i": "Beras Kualitas Medium I",
    "beras kualitas bawah 1": "Beras Kualitas Medium I",
    "beras medium / kualitas bawah i": "Beras Kualitas Medium I",
    # Bawang
    "bawang merah": "Bawang Merah",
    "bawang putih": "Bawang Putih",
    "bawang putih honan (impor)": "Bawang Putih",
    "bawang putih (impor)": "Bawang Putih",
    # Cabai
    "cabai merah": "Cabai Merah",
    "cabai merah keriting": "Cabai Merah",
    "cabai merah besar": "Cabai Merah",
    "cabe merah": "Cabai Merah",
    "cabe merah keriting": "Cabai Merah",
    "cabai rawit": "Cabai Rawit",
    "cabai rawit merah": "Cabai Rawit",
    "cabai rawit hijau": "Cabai Rawit",
    "cabe rawit": "Cabai Rawit",
    "cabe rawit merah": "Cabai Rawit",
    # Daging & Telur
    "daging ayam": "Daging Ayam Ras Segar",
    "daging ayam ras": "Daging Ayam Ras Segar",
    "daging ayam ras segar": "Daging Ayam Ras Segar",
    "ayam ras": "Daging Ayam Ras Segar",
    "daging sapi": "Daging Sapi Kualitas I",
    "daging sapi kualitas 1": "Daging Sapi Kualitas I",
    "daging sapi kualitas i": "Daging Sapi Kualitas I",
    "daging sapi kualitas 2": "Daging Sapi Kualitas I",
    "daging sapi kualitas ii": "Daging Sapi Kualitas I",
    "daging sapi murni": "Daging Sapi Kualitas I",
    "telur ayam": "Telur Ayam Ras Segar",
    "telur ayam ras": "Telur Ayam Ras Segar",
    "telur ayam ras segar": "Telur Ayam Ras Segar",
    # Minyak & Gula
    "minyak goreng": "Minyak Goreng Kemasan Bermerk 1",
    "minyak goreng curah": "Minyak Goreng Kemasan Bermerk 1",
    "minyak goreng kemasan": "Minyak Goreng Kemasan Bermerk 1",
    "minyak goreng kemasan bermerk 1": "Minyak Goreng Kemasan Bermerk 1",
    "minyak goreng kemasan bermerk i": "Minyak Goreng Kemasan Bermerk 1",
    "minyak goreng kemasan bermerk 2": "Minyak Goreng Kemasan Bermerk 1",
    "minyak goreng kemasan bermerk ii": "Minyak Goreng Kemasan Bermerk 1",
    "gula pasir": "Gula Pasir Kualitas Premium",
    "gula pasir lokal": "Gula Pasir Kualitas Premium",
    "gula pasir premium": "Gula Pasir Kualitas Premium",
    "gula pasir kualitas premium": "Gula Pasir Kualitas Premium",
}

MODEL_VALID = ["LSTM", "XGBoost", "Naive"]

EW_STATUS = {
    "NORMAL": "Normal",
    "WASPADA": "Waspada",
    "TINGGI": "Tinggi",
    "TIDAK_CUKUP": "Data Belum Memadai",
}

SATUAN_DEFAULT = {
    "Bawang Merah": "kg",
    "Bawang Putih": "kg",
    "Beras Kualitas Medium I": "kg",
    "Cabai Merah": "kg",
    "Cabai Rawit": "kg",
    "Daging Ayam Ras Segar": "kg",
    "Daging Sapi Kualitas I": "kg",
    "Minyak Goreng Kemasan Bermerk 1": "liter",
    "Gula Pasir Kualitas Premium": "kg",
    "Telur Ayam Ras Segar": "kg",
}

# FOKUS RISET UTAMA: JAWA TIMUR
PROVINSI_UTAMA = "Jawa Timur"
MIN_PROVINSI_NASIONAL = 5

USER_TYPES = {
    "pemerintah_daerah": "Pemerintah Daerah",
    "analis_peneliti": "Analis & Peneliti",
    "pelaku_usaha": "Pedagang dan Pengusaha",
    "masyarakat_umum": "Masyarakat Umum",
}

KOMODITAS_COLORS = {
    "Bawang Merah": "#dc2626",
    "Bawang Putih": "#9333ea",
    "Beras Kualitas Medium I": "#16a34a",
    "Cabai Merah": "#ea580c",
    "Cabai Rawit": "#f97316",
    "Daging Ayam Ras Segar": "#ca8a04",
    "Daging Sapi Kualitas I": "#b45309",
    "Minyak Goreng Kemasan Bermerk 1": "#0284c7",
    "Gula Pasir Kualitas Premium": "#db2777",
    "Telur Ayam Ras Segar": "#eab308",
}
