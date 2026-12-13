"""
Food Price Intelligence System — Versi Streamlit (100% Selaras dengan Website React)
Provinsi Jawa Timur (Data Aktual PIHPS & Output Modeling Google Colab)
"""
from pathlib import Path
from datetime import timedelta
import base64
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "backend" / "data" / "output_final"
PUBLIC_DIR = BASE_DIR / "frontend" / "public"
LOGO_WEB = PUBLIC_DIR / "logo.jpg"
LOGO_PEMDA = PUBLIC_DIR / "pemda-jatim.webp"

st.set_page_config(
    page_title="Food Price Intelligence Jawa Timur",
    page_icon=str(LOGO_WEB) if LOGO_WEB.exists() else ":material/monitoring:",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
    }
    .block-container {
        padding-top: 2.2rem !important;
        padding-bottom: 2rem !important;
        max-width: 1320px;
    }
    .stApp {
        background-color: #F8FAFC;
    }
    .fp-topbar {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 12px 18px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 18px;
        box-shadow: 0 1px 3px rgba(15,23,42,0.04);
    }
    .fp-live-pill {
        background: #F1F5F9;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 12px;
        font-family: 'JetBrains Mono', monospace;
        color: #334155;
        display: inline-flex;
        align-items: center;
        gap: 8px;
    }
    .fp-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #10B981;
        display: inline-block;
    }
    .fp-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 16px;
        box-shadow: 0 2px 6px rgba(15,23,42,0.04);
        height: 100%;
    }
    .fp-kpi-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #64748B;
        font-family: 'JetBrains Mono', monospace;
    }
    .fp-kpi-val {
        font-size: 22px;
        font-weight: 800;
        color: #0F172A;
        margin-top: 6px;
        font-variant-numeric: tabular-nums;
    }
    .fp-kpi-sub {
        font-size: 12px;
        color: #475569;
        margin-top: 4px;
    }
    .fp-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 10px;
        font-weight: 700;
        background: #ECFDF5;
        color: #047857;
        border: 1px solid #A7F3D0;
    }
    .fp-badge-warn {
        background: #FFFBEB;
        color: #B45309;
        border: 1px solid #FDE68A;
    }
    .fp-badge-danger {
        background: #FFF1F2;
        color: #BE123C;
        border: 1px solid #FECDD3;
    }
    .fp-insight {
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        border-radius: 12px;
        padding: 14px 18px;
        font-size: 13px;
        color: #064E3B;
        margin-bottom: 16px;
    }
    .fp-login-hero {
        background: linear-gradient(135deg, #ECFDF5 0%, #FFFFFF 60%, #F8FAFC 100%);
        border: 1px solid #E2E8F0;
        border-radius: 18px;
        padding: 32px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

KOMODITAS_LIST = [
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
KATEGORI_KOMODITAS = {
    "Bawang Merah": "Bumbu Dapur",
    "Bawang Putih": "Bumbu Dapur",
    "Beras Kualitas Medium I": "Bahan Pokok",
    "Cabai Merah": "Bumbu Dapur",
    "Cabai Rawit": "Bumbu Dapur",
    "Daging Ayam Ras Segar": "Protein Hewani",
    "Daging Sapi Kualitas I": "Protein Hewani",
    "Minyak Goreng Kemasan Bermerk 1": "Kebutuhan Pokok",
    "Gula Pasir Kualitas Premium": "Kebutuhan Pokok",
    "Telur Ayam Ras Segar": "Protein Hewani",
}
SATUAN_MAP = {"Minyak Goreng Kemasan Bermerk 1": "liter"}
HORIZON_OPTIONS = [3, 7, 14, 30, 90, 365]

DEMO_USERS = {
    "pemda": {"pass": "Pemda123!", "role": "admin", "email": "pemda@foodprice.local", "label": "Pemerintah Daerah", "active": True},
    "analis": {"pass": "Analis123!", "role": "user", "email": "analis@foodprice.local", "label": "Analis & Peneliti", "active": True},
    "pelaku_usaha": {"pass": "Usaha123!", "role": "user", "email": "usaha@foodprice.local", "label": "Pelaku Usaha Pangan", "active": True},
    "pengguna": {"pass": "User123!", "role": "user", "email": "pengguna@foodprice.local", "label": "Masyarakat Umum", "active": True},
}


def img_to_b64(path: Path) -> str:
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def get_satuan(kom: str) -> str:
    return SATUAN_MAP.get(kom, "kg")


def fmt_rp(val) -> str:
    if val is None or pd.isna(val):
        return "-"
    return f"Rp {round(float(val)):,}".replace(",", ".")


def norm_kom(name: str) -> str:
    s = str(name).strip()
    return "Daging Sapi Kualitas I" if s == "Daging Sapi Kualitas 1" else s


@st.cache_data
def load_all_data():
    df_prices = pd.read_csv(DATA_DIR / "cleaned_datapangan_jatim.csv")
    df_prices["komoditas"] = df_prices["nama_komoditas"].apply(norm_kom)
    df_prices["tanggal"] = pd.to_datetime(df_prices["tanggal"])
    df_prices["harga"] = pd.to_numeric(df_prices["harga"])
    df_prices = df_prices.sort_values(["komoditas", "tanggal"]).reset_index(drop=True)

    df_vol = pd.read_csv(DATA_DIR / "statistik_deskriptif_volatilitas.csv")
    df_vol["nama_komoditas"] = df_vol["nama_komoditas"].apply(norm_kom)

    df_yearly = pd.read_csv(DATA_DIR / "harga_rata2_tahunan.csv")
    df_yearly["nama_komoditas"] = df_yearly["nama_komoditas"].apply(norm_kom)

    df_hb = pd.read_csv(DATA_DIR / "efek_hari_besar.csv")
    df_hb["nama_komoditas"] = df_hb["nama_komoditas"].apply(norm_kom)

    df_fc = pd.read_csv(DATA_DIR / "prediksi_ke_depan.csv")
    df_fc["Komoditas"] = df_fc["Komoditas"].apply(norm_kom)

    df_eval = pd.read_csv(DATA_DIR / "evaluasi_per_komoditas_horizon.csv")
    df_eval["Komoditas"] = df_eval["Komoditas"].apply(norm_kom)

    df_test = pd.read_csv(DATA_DIR / "prediksi_data_test.csv")
    df_test["nama_komoditas"] = df_test["nama_komoditas"].apply(norm_kom)
    df_test["tanggal_target"] = pd.to_datetime(df_test["tanggal_target"])

    return df_prices, df_vol, df_yearly, df_hb, df_fc, df_eval, df_test


df_prices, df_vol, df_yearly, df_hb, df_fc, df_eval, df_test = load_all_data()
MAX_DATE = df_prices["tanggal"].max()
MIN_DATE = df_prices["tanggal"].min()

if "auth_user" not in st.session_state:
    st.session_state.auth_user = None
if "ew_waspada" not in st.session_state:
    st.session_state.ew_waspada = 5.0
if "ew_tinggi" not in st.session_state:
    st.session_state.ew_tinggi = 10.0
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Dashboard Eksekutif"
if "users_db" not in st.session_state:
    st.session_state.users_db = {k: dict(v) for k, v in DEMO_USERS.items()}


# ===========================================================================
# HALAMAN LOGIN (2-PANEL PORTAL AKSES PENGGUNA)
# ===========================================================================
if st.session_state.auth_user is None:
    col_left, col_right = st.columns([1.25, 1], gap="large")

    with col_left:
        logo_b64 = img_to_b64(LOGO_WEB)
        logo_html = (
            f'<img src="data:image/jpeg;base64,{logo_b64}" style="width:52px;height:52px;border-radius:12px;object-fit:contain;background:#fff;padding:3px;border:1px solid #E2E8F0;" />'
            if logo_b64 else ""
        )
        st.markdown(
            f"""
            <div class="fp-login-hero">
              <div style="display:flex;align-items:center;gap:12px;margin-bottom:28px;">
                {logo_html}
                <div>
                  <div style="font-weight:800;font-size:17px;color:#0F172A;">Food Price Intelligence</div>
                  <div style="font-size:12px;color:#047857;font-weight:700;">Provinsi Jawa Timur</div>
                </div>
              </div>
              <div class="fp-badge" style="margin-bottom:16px;">● PEMANTAUAN & PREDIKSI HARGA PANGAN JAWA TIMUR</div>
              <h1 style="font-size:34px;font-weight:900;line-height:1.15;color:#0F172A;margin-bottom:16px;">
                Sistem Informasi &amp; Prediksi Harga Pangan Jawa Timur.
              </h1>
              <p style="font-size:14px;color:#334155;line-height:1.65;margin-bottom:24px;">
                Platform resmi berbasis data PIHPS Bank Indonesia untuk memantau harga pangan harian, mendeteksi lonjakan harga lebih awal, dan memproyeksikan tren harga ke depan bagi masyarakat, pelaku usaha, dan pemerintah daerah.
              </p>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:13px;font-weight:600;color:#1E293B;border-top:1px solid #E2E8F0;padding-top:16px;">
                <div>✅ 10 Komoditas Pokok Jawa Timur</div>
                <div>✅ Prediksi Harga 3 s.d. 365 Hari</div>
                <div>✅ Akses Sesuai Peran Pengguna</div>
                <div>✅ Data Aktual Resmi PIHPS</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.subheader("Portal Akses Pengguna")
        st.caption("Klik salah satu **Akun Demo** di bawah untuk mengisi otomatis, atau masuk sebagai Tamu.")

        if "login_u" not in st.session_state:
            st.session_state.login_u = "pemda"
            st.session_state.login_p = "Pemda123!"

        r1, r2 = st.columns(2)
        with r1:
            if st.button("🏛️ Pemerintah Daerah", width="stretch"):
                st.session_state.login_u, st.session_state.login_p = "pemda", "Pemda123!"
            if st.button("🏪 Pelaku Usaha Pangan", width="stretch"):
                st.session_state.login_u, st.session_state.login_p = "pelaku_usaha", "Usaha123!"
        with r2:
            if st.button("🔬 Analis & Peneliti", width="stretch"):
                st.session_state.login_u, st.session_state.login_p = "analis", "Analis123!"
            if st.button("👥 Masyarakat Umum", width="stretch"):
                st.session_state.login_u, st.session_state.login_p = "pengguna", "User123!"

        with st.form("login_form"):
            u_in = st.text_input("Username Akun", value=st.session_state.login_u)
            p_in = st.text_input("Kata Sandi", value=st.session_state.login_p, type="password")
            submitted = st.form_submit_button("Masuk ke Dashboard →", type="primary", width="stretch")

        if submitted:
            u_key = u_in.strip().lower()
            users_map = st.session_state.users_db
            if u_key in users_map and users_map[u_key]["pass"] == p_in and users_map[u_key]["active"]:
                st.session_state.auth_user = {"username": u_key, **users_map[u_key]}
                st.rerun()
            else:
                st.error("Username atau kata sandi tidak cocok. Klik salah satu Akun Demo di atas untuk akses cepat.")

        c_g1, c_g2 = st.columns(2)
        with c_g1:
            if st.button("Masuk sebagai Tamu", width="stretch"):
                st.session_state.auth_user = {"username": "pengguna", **st.session_state.users_db["pengguna"]}
                st.rerun()
        with c_g2:
            with st.popover("Daftar Akun Baru", width="stretch"):
                reg_role = st.selectbox("Peran", ["Masyarakat Umum", "Pelaku Usaha Pangan"])
                reg_u = st.text_input("Username Baru", key="reg_u")
                reg_e = st.text_input("Email", key="reg_e")
                reg_p = st.text_input("Kata Sandi (min. 6)", type="password", key="reg_p")
                if st.button("Daftar & Masuk", type="primary"):
                    if len(reg_u.strip()) >= 3 and len(reg_p) >= 6:
                        uname = reg_u.strip().lower()
                        st.session_state.users_db[uname] = {
                            "pass": reg_p,
                            "role": "user",
                            "email": reg_e.strip() or f"{uname}@publik.local",
                            "label": reg_role,
                            "active": True,
                        }
                        st.session_state.auth_user = {"username": uname, **st.session_state.users_db[uname]}
                        st.rerun()
                    else:
                        st.warning("Username minimal 3 huruf & kata sandi minimal 6 huruf.")
    st.stop()


# ---------------------------------------------------------------------------
# SIDEBAR & TOP HEADER BAR (SETELAH LOGIN)
# ---------------------------------------------------------------------------
curr_user = st.session_state.auth_user
is_admin = curr_user["role"] == "admin"

with st.sidebar:
    c_l, c_t = st.columns([1, 3])
    with c_l:
        if LOGO_WEB.exists():
            st.image(str(LOGO_WEB), width=48)
    with c_t:
        st.markdown("**Food Price Intelligence**")
        st.caption("Provinsi Jawa Timur")

    st.divider()
    c_u1, c_u2 = st.columns([1, 3.2])
    with c_u1:
        if is_admin and LOGO_PEMDA.exists():
            st.image(str(LOGO_PEMDA), width=36)
        else:
            st.markdown("### 👤")
    with c_u2:
        st.markdown(f"**{curr_user['username']}**")
        st.caption(curr_user["label"])

    st.divider()
    st.caption("ANALITIK KOMODITAS")
    nav_items = [
        "Dashboard Eksekutif",
        "Business Intelligence",
        "Analisis Historis",
        "Disparitas & Komparasi",
        "Prediksi Harga Pangan",
        "Sistem Early Warning",
    ]
    if is_admin:
        nav_items.extend(["Manajemen Akun (Admin)", "Parameter Sistem (Admin)"])

    for item in nav_items:
        is_active = st.session_state.nav_page == item
        if st.button(
            item,
            key=f"nav_{item}",
            type="primary" if is_active else "secondary",
            width="stretch",
        ):
            st.session_state.nav_page = item
            st.rerun()

    menu = st.session_state.nav_page

    st.divider()
    if st.button("Keluar dari Sistem", width="stretch"):
        st.session_state.auth_user = None
        st.rerun()


pemda_b64 = img_to_b64(LOGO_PEMDA)
role_icon_html = (
    f'<img src="data:image/webp;base64,{pemda_b64}" style="width:16px;height:16px;object-fit:contain;" />'
    if is_admin and pemda_b64 else "👤"
)
st.markdown(
    f"""
    <div class="fp-topbar">
      <div class="fp-live-pill">
        <span class="fp-dot"></span>
        <strong>DATA TERKINI:</strong> Intelijen Harga Pangan Jawa Timur (PIHPS)
      </div>
      <div style="display:flex;align-items:center;gap:8px;font-size:12px;font-weight:700;color:#1E293B;">
        {role_icon_html}
        <span>{curr_user['label']}</span>
        <span class="fp-badge">{curr_user['username']}</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


def classify_ew(pct_7: float) -> str:
    if pct_7 >= st.session_state.ew_tinggi:
        return "TEKANAN"
    if pct_7 >= st.session_state.ew_waspada:
        return "WASPADA"
    if pct_7 <= -st.session_state.ew_waspada:
        return "PENURUNAN"
    return "NORMAL"


def build_latest_summary():
    rows = []
    for k in KOMODITAS_LIST:
        sub = df_prices[df_prices["komoditas"] == k].sort_values("tanggal")
        last_p = float(sub["harga"].iloc[-1])
        prev_1 = float(sub["harga"].iloc[-2]) if len(sub) > 1 else last_p
        prev_7 = float(sub["harga"].iloc[-6]) if len(sub) > 6 else prev_1
        prev_30 = float(sub["harga"].iloc[-22]) if len(sub) > 22 else prev_7
        pct_1 = ((last_p - prev_1) / prev_1) * 100 if prev_1 else 0.0
        pct_7 = ((last_p - prev_7) / prev_7) * 100 if prev_7 else 0.0
        pct_30 = ((last_p - prev_30) / prev_30) * 100 if prev_30 else 0.0
        rows.append({
            "Komoditas": k,
            "Kategori": KATEGORI_KOMODITAS.get(k, "Pangan"),
            "Satuan": get_satuan(k),
            "Harga Terakhir": last_p,
            "Perubahan 1H (%)": round(pct_1, 2),
            "Perubahan 7H (%)": round(pct_7, 2),
            "Perubahan 30H (%)": round(pct_30, 2),
            "Status": classify_ew(pct_7),
        })
    return pd.DataFrame(rows)


df_summary = build_latest_summary()


def render_kpi_card(col, label, val, sub, badge, variant="ok"):
    cls = "fp-badge fp-badge-danger" if variant == "danger" else ("fp-badge fp-badge-warn" if variant == "warn" else "fp-badge")
    col.markdown(
        f"""
        <div class="fp-card">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span class="fp-kpi-label">{label}</span>
            <span class="{cls}">{badge}</span>
          </div>
          <div class="fp-kpi-val">{val}</div>
          <div class="fp-kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ===========================================================================
# 1. DASHBOARD EKSEKUTIF
# ===========================================================================
if menu == "Dashboard Eksekutif":
    st.markdown("### Dashboard Eksekutif — Provinsi Jawa Timur")
    st.caption(f"Pemantauan 10 Komoditas Strategis · Data Aktual PIHPS s.d. {MAX_DATE.strftime('%d %B %Y')}")

    top_mover = df_summary.loc[df_summary["Perubahan 7H (%)"].abs().idxmax()]
    n_tekanan = int(df_summary["Status"].isin(["WASPADA", "TEKANAN"]).sum())

    c1, c2, c3, c4 = st.columns(4)
    render_kpi_card(c1, "Komoditas Terpantau", "10 Item", "Cakupan Lengkap Jawa Timur", "AKTIF")
    render_kpi_card(c2, "Anomali / Tekanan", f"{n_tekanan} Item", "Komoditas di atas ambang batas", "INTERVENSI" if n_tekanan else "STABIL", variant="warn" if n_tekanan else "ok")
    render_kpi_card(c3, "Pergerakan Terbesar", top_mover["Komoditas"], f"{top_mover['Perubahan 7H (%)']:+.2f}%", "VOLATIL", variant="warn")
    render_kpi_card(c4, "Integritas Basis Data", "Data Aktual", "Terintegrasi PIHPS Bank Indonesia", "0 DUMMY")

    c_v1, c_v2 = st.columns([2, 1])
    with c_v1:
        sort_opt = st.radio("Urutkan:", ["Perpindahan Terbesar", "Nama Komoditas"], horizontal=True)
    with c_v2:
        view_opt = st.radio("Tampilan:", ["Tabel", "Kartu Grid"], horizontal=True)

    disp = df_summary.copy()
    if sort_opt == "Perpindahan Terbesar":
        disp = disp.reindex(disp["Perubahan 7H (%)"].abs().sort_values(ascending=False).index)
    else:
        disp = disp.sort_values("Komoditas")

    if view_opt == "Tabel":
        disp_fmt = disp[["Komoditas", "Kategori", "Satuan", "Harga Terakhir", "Perubahan 1H (%)", "Perubahan 7H (%)", "Status"]].copy()
        disp_fmt["Harga Terakhir"] = disp_fmt["Harga Terakhir"].apply(fmt_rp)
        disp_fmt["Perubahan 1H (%)"] = disp_fmt["Perubahan 1H (%)"].map(lambda x: f"{x:+.2f}%")
        disp_fmt["Perubahan 7H (%)"] = disp_fmt["Perubahan 7H (%)"].map(lambda x: f"{x:+.2f}%")
        st.dataframe(disp_fmt, width="stretch", hide_index=True)
    else:
        cols = st.columns(5)
        for idx, (_, row) in enumerate(disp.iterrows()):
            with cols[idx % 5]:
                render_kpi_card(
                    st,
                    row["Kategori"],
                    fmt_rp(row["Harga Terakhir"]),
                    f"{row['Komoditas']} ({row['Perubahan 7H (%)']:+.2f}%)",
                    row["Status"],
                    variant="danger" if row["Status"] == "TEKANAN" else ("warn" if row["Status"] == "WASPADA" else "ok"),
                )

    col_k, col_d = st.columns([2, 1])
    with col_k:
        kom_dash = st.selectbox("Pilih Komoditas", KOMODITAS_LIST, key="dash_kom")
    with col_d:
        hari_dash = st.radio("Kurva Dinamika Historis", [7, 30], horizontal=True, format_func=lambda x: f"{x} Hari")

    sub_dash = df_prices[
        (df_prices["komoditas"] == kom_dash)
        & (df_prices["tanggal"] >= MAX_DATE - timedelta(days=hari_dash))
    ]
    fig = px.area(
        sub_dash,
        x="tanggal",
        y="harga",
        title=f"Kurva Dinamika Historis {hari_dash} Hari (Jawa Timur) — {kom_dash}",
        labels={"tanggal": "Tanggal", "harga": f"Harga (Rp/{get_satuan(kom_dash)})"},
        color_discrete_sequence=["#059669"],
    )
    fig.update_layout(hovermode="x unified", plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
    st.plotly_chart(fig, width="stretch")


# ===========================================================================
# 2. BUSINESS INTELLIGENCE
# ===========================================================================
elif menu == "Business Intelligence":
    st.markdown("### Business Intelligence Harga Pangan Jawa Timur")
    st.caption(f"Periode: Jan 2021 – Sep 2026 | Total Observasi: {len(df_prices):,} Baris".replace(",", "."))

    top_up = df_summary.sort_values("Perubahan 30H (%)", ascending=False).iloc[0]
    top_dn = df_summary.sort_values("Perubahan 30H (%)", ascending=True).iloc[0]
    k1, k2, k3, k4 = st.columns(4)
    render_kpi_card(k1, "Komoditas Terdaftar", "10 Item", "Pangan Pokok Jawa Timur", "AKTIF")
    render_kpi_card(k2, "Cakupan Observasi", "14.7K", "Jan 2021 – Sep 2026", "TERVERIFIKASI")
    render_kpi_card(k3, "Lonjakan Tertinggi", top_up["Komoditas"], f"{top_up['Perubahan 30H (%)']:+.2f}% (30 Hari)", "PERHATIAN", variant="warn")
    render_kpi_card(k4, "Penurunan Terbesar", top_dn["Komoditas"], f"{top_dn['Perubahan 30H (%)']:+.2f}% (30 Hari)", "TURUN")

    high_p = df_vol.sort_values("Rata-rata (Rp)", ascending=False).iloc[0]
    low_p = df_vol.sort_values("Rata-rata (Rp)", ascending=True).iloc[0]
    high_cv = df_vol.sort_values("CV (%)", ascending=False).iloc[0]
    st.markdown(
        f"""
        <div class="fp-insight">
          <strong>Ringkasan Temuan Utama (Jan 2021 – Sep 2026):</strong>
          Rata-rata nominal tertinggi adalah <strong>{high_p['nama_komoditas']}</strong> ({fmt_rp(high_p['Rata-rata (Rp)'])}/kg)
          dan terendah <strong>{low_p['nama_komoditas']}</strong> ({fmt_rp(low_p['Rata-rata (Rp)'])}/kg).
          Dari sisi gejolak persentase, <strong>{high_cv['nama_komoditas']}</strong> mencatat CV tertinggi sebesar <strong>{high_cv['CV (%)']}%</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_avg, tab_trend, tab_vol = st.tabs([
        "Tingkat Harga Rata-Rata",
        "Tren Dinamika Multi-Komoditas",
        "Indeks Disparitas & Volatilitas",
    ])

    with tab_avg:
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            mode_sapi = st.radio("Cakupan Komoditas", ["Semua (10)", "Tanpa D. Sapi (9)"], horizontal=True)
        bi_df = df_vol.copy()
        if mode_sapi == "Tanpa D. Sapi (9)":
            bi_df = bi_df[~bi_df["nama_komoditas"].str.contains("Daging Sapi")]

        grand_avg = round(bi_df["Rata-rata (Rp)"].mean())
        with col_f2:
            st.download_button(
                "Unduh Ringkasan CSV",
                data=bi_df.to_csv(index=False).encode("utf-8"),
                file_name="ringkasan_bi_pangan_jatim.csv",
                mime="text/csv",
                width="stretch",
            )

        fig_bar = px.bar(
            bi_df.sort_values("Rata-rata (Rp)", ascending=False),
            x="nama_komoditas",
            y="Rata-rata (Rp)",
            color="CV (%)",
            color_continuous_scale="Emrld",
            hover_data=["Min (Rp)", "Maks (Rp)", "CV (%)", "Lonjakan >|10%| (kali)"],
            title=f"Rata-Rata Harga Pangan Periode Penuh (Garis Acuan: {fmt_rp(grand_avg)})",
        )
        fig_bar.add_hline(y=grand_avg, line_dash="dash", line_color="#D97706", annotation_text=f"Garis Acuan ({fmt_rp(grand_avg)})")
        fig_bar.update_layout(xaxis_title="", yaxis_title="Harga Rata-rata (Rp)", plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_bar, width="stretch")

        st.info(
            "Grafik ini menampilkan rata-rata harga nominal periode penuh (Jan 2021 – Sep 2026), bukan lonjakan sesaat. "
            "Daging Sapi Kualitas I berada paling atas karena struktur harga per kg-nya memang lebih tinggi. "
            "Gunakan opsi **Tanpa D. Sapi (9)** untuk melihat perbedaan 9 komoditas lainnya lebih jelas."
        )

        # 10 Kartu Spread (Min & Maks) seperti di React BIDashboardPage
        grid_cols = st.columns(5)
        for idx, (_, row) in enumerate(bi_df.iterrows()):
            with grid_cols[idx % 5]:
                render_kpi_card(
                    st,
                    row["nama_komoditas"],
                    fmt_rp(row["Rata-rata (Rp)"]),
                    f"Min: {fmt_rp(row['Min (Rp)'])} · Max: {fmt_rp(row['Maks (Rp)'])}",
                    f"CV {row['CV (%)']}%",
                )

    with tab_trend:
        sub_60 = df_prices[
            (df_prices["komoditas"].isin(KOMODITAS_LIST[:6]))
            & (df_prices["tanggal"] >= MAX_DATE - timedelta(days=90))
        ]
        fig_multi = px.line(
            sub_60,
            x="tanggal",
            y="harga",
            color="komoditas",
            title="Dinamika Harga Multi-Komoditas Jawa Timur (90 Hari Terakhir)",
        )
        fig_multi.update_layout(hovermode="x unified", plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_multi, width="stretch")

    with tab_vol:
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            fig_radar = go.Figure(
                data=go.Scatterpolar(
                    r=df_vol["CV (%)"].tolist(),
                    theta=df_vol["nama_komoditas"].tolist(),
                    fill="toself",
                    line_color="#059669",
                )
            )
            fig_radar.update_layout(title="Peta Radar Volatilitas Komoditas (CV %)", polar=dict(radialaxis=dict(visible=True)))
            st.plotly_chart(fig_radar, width="stretch")
        with col_r2:
            fig_cv = px.bar(
                df_vol.sort_values("CV (%)", ascending=True),
                x="CV (%)",
                y="nama_komoditas",
                orientation="h",
                color="CV (%)",
                color_continuous_scale="YlOrRd",
                title="Peringkat Volatilitas Harga (CV %)",
            )
            fig_cv.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
            st.plotly_chart(fig_cv, width="stretch")

        st.dataframe(df_vol, width="stretch", hide_index=True)
        st.subheader("Dampak Periode Hari Besar Keagamaan Nasional (%)")
        st.dataframe(df_hb, width="stretch", hide_index=True)


# ===========================================================================
# 3. ANALISIS HISTORIS
# ===========================================================================
elif menu == "Analisis Historis":
    st.markdown("### Analisis Historis Harga — Provinsi Jawa Timur")

    c_k, c_r = st.columns([2, 2])
    with c_k:
        kom_h = st.selectbox("Pilih Komoditas", KOMODITAS_LIST, key="hist_kom")
    with c_r:
        rentang_h = st.selectbox("Rentang Waktu", [7, 30, 90, 180, 365], index=1, format_func=lambda x: f"{x} Hari")

    use_custom = st.checkbox("Gunakan rentang tanggal kustom")
    if use_custom:
        cd1, cd2 = st.columns(2)
        d_start = cd1.date_input("Tanggal Mulai", value=(MAX_DATE - timedelta(days=90)).date(), min_value=MIN_DATE.date(), max_value=MAX_DATE.date())
        d_end = cd2.date_input("Tanggal Akhir", value=MAX_DATE.date(), min_value=MIN_DATE.date(), max_value=MAX_DATE.date())
        sub_h = df_prices[
            (df_prices["komoditas"] == kom_h)
            & (df_prices["tanggal"].dt.date >= d_start)
            & (df_prices["tanggal"].dt.date <= d_end)
        ].copy()
    else:
        sub_h = df_prices[
            (df_prices["komoditas"] == kom_h)
            & (df_prices["tanggal"] >= MAX_DATE - timedelta(days=rentang_h))
        ].copy()

    sub_h["perubahan_pct"] = sub_h["harga"].pct_change().fillna(0) * 100

    s1, s2, s3, s4, s5 = st.columns(5)
    render_kpi_card(s1, "Rata-rata", fmt_rp(sub_h["harga"].mean()), "Rata-rata periode", "MEAN")
    render_kpi_card(s2, "Harga Terendah", fmt_rp(sub_h["harga"].min()), "Nilai Minimum", "MIN")
    render_kpi_card(s3, "Harga Tertinggi", fmt_rp(sub_h["harga"].max()), "Nilai Maksimum", "MAX", variant="warn")
    render_kpi_card(s4, "Standar Deviasi", fmt_rp(sub_h["harga"].std()), "Sebaran Harga", "STD")
    render_kpi_card(s5, "Total Observasi", f"{len(sub_h)} Hari", "Data Aktual PIHPS", "VALID")

    fig_h = px.area(
        sub_h,
        x="tanggal",
        y="harga",
        title=f"Grafik Pergerakan Harga Historis — {kom_h}",
        color_discrete_sequence=["#059669"],
    )
    fig_h.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
    st.plotly_chart(fig_h, width="stretch")

    # Grafik Fluktuasi Harian (%) seperti di React HistoricalPage
    sub_h["warna"] = sub_h["perubahan_pct"].apply(lambda v: "#ef4444" if v > 0 else "#16a34a")
    fig_pct = go.Figure(
        go.Bar(
            x=sub_h["tanggal"],
            y=sub_h["perubahan_pct"],
            marker_color=sub_h["warna"],
            name="Perubahan (%)",
        )
    )
    fig_pct.update_layout(title="Perubahan Harga Harian (%)", yaxis_title="%", plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF", height=260)
    st.plotly_chart(fig_pct, width="stretch")

    st.subheader("Tabel Log Pencatatan Harga (Semua Tanggal)")
    f1, f2, f3 = st.columns([1.5, 1.5, 1])
    with f1:
        cari_tgl = st.text_input("Cari tanggal (YYYY-MM)", placeholder="mis. 2026-09")
    with f2:
        arah = st.selectbox("Filter Perubahan Harian (%)", ["Semua", "Naik (+%)", "Turun (-%)", "Tetap (0%)"])
    with f3:
        st.download_button(
            "Unduh CSV",
            data=sub_h.to_csv(index=False).encode("utf-8"),
            file_name=f"historis_{kom_h.lower().replace(' ', '_')}.csv",
            mime="text/csv",
            width="stretch",
        )

    log_df = sub_h.sort_values("tanggal", ascending=False).copy()
    if cari_tgl:
        log_df = log_df[log_df["tanggal"].dt.strftime("%Y-%m-%d").str.contains(cari_tgl)]
    if arah == "Naik (+%)":
        log_df = log_df[log_df["perubahan_pct"] > 0]
    elif arah == "Turun (-%)":
        log_df = log_df[log_df["perubahan_pct"] < 0]
    elif arah == "Tetap (0%)":
        log_df = log_df[log_df["perubahan_pct"] == 0]

    log_disp = pd.DataFrame({
        "Tanggal": log_df["tanggal"].dt.strftime("%Y-%m-%d"),
        "Harga": log_df["harga"].apply(fmt_rp),
        "Perubahan Harian (%)": log_df["perubahan_pct"].map(lambda x: f"{x:+.2f}%"),
        "Status": "Aktual PIHPS",
    })
    st.dataframe(log_disp, width="stretch", hide_index=True)


# ===========================================================================
# 4. DISPARITAS & KOMPARASI
# ===========================================================================
elif menu == "Disparitas & Komparasi":
    st.markdown("### Disparitas & Komparasi — Provinsi Jawa Timur")

    horizon_cmp = st.radio(
        "Horizon / Rentang Hari",
        HORIZON_OPTIONS,
        index=3,
        horizontal=True,
        format_func=lambda x: f"{x} Hari",
    )

    tab_k, tab_y = st.tabs(["Antarkomoditas", "Harga Rata-rata Tahunan"])

    with tab_k:
        pilihan = st.multiselect(
            "Pilih Komoditas untuk Dibandingkan (10 Komoditas Jawa Timur)",
            KOMODITAS_LIST,
            default=[KOMODITAS_LIST[0], KOMODITAS_LIST[2], KOMODITAS_LIST[4]],
        )
        if pilihan:
            sub_c = df_prices[
                (df_prices["komoditas"].isin(pilihan))
                & (df_prices["tanggal"] >= MAX_DATE - timedelta(days=horizon_cmp))
            ]
            fig_c = px.line(
                sub_c,
                x="tanggal",
                y="harga",
                color="komoditas",
                title=f"Perbandingan Harga Antarkomoditas ({horizon_cmp} Hari Terakhir)",
            )
            fig_c.update_layout(hovermode="x unified", plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
            st.plotly_chart(fig_c, width="stretch")

    with tab_y:
        kom_y = st.selectbox("Pilih Komoditas (Rata-rata Tahunan Jawa Timur)", KOMODITAS_LIST, index=2)
        sub_y = df_prices[df_prices["komoditas"] == kom_y].copy()
        sub_y["Tahun"] = sub_y["tanggal"].dt.year.astype(str)
        agg_y = sub_y.groupby("Tahun")["harga"].agg(
            Rata_rata="mean", Minimum="min", Maksimum="max", Hari="count"
        ).reset_index()

        fig_y = px.bar(
            agg_y,
            x="Tahun",
            y=["Minimum", "Rata_rata", "Maksimum"],
            barmode="group",
            title=f"Harga Rata-rata Tahunan Jawa Timur — {kom_y} (2021–2026)",
        )
        fig_y.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_y, width="stretch")
        st.dataframe(agg_y, width="stretch", hide_index=True)


# ===========================================================================
# 5. PREDIKSI HARGA PANGAN
# ===========================================================================
elif menu == "Prediksi Harga Pangan":
    st.markdown("### Analisis Prediksi & Proyeksi Harga Pangan (Output Asli Penelitian)")

    c_pk, c_ph = st.columns([2, 2])
    with c_pk:
        kom_p = st.selectbox("Komoditas", KOMODITAS_LIST, key="pred_kom")
    with c_ph:
        hor_p = st.selectbox("Horizon Prediksi", HORIZON_OPTIONS, index=1, format_func=lambda x: f"{x} Hari")

    tab_proj, tab_eval = st.tabs(["Proyeksi Multi-Horizon", "Evaluasi Model & Backtest"])

    with tab_proj:
        fc_sub = df_fc[(df_fc["Komoditas"] == kom_p) & (df_fc["Horizon (hari)"] <= hor_p)].copy()
        hist_tail = df_prices[df_prices["komoditas"] == kom_p].tail(60 if hor_p >= 90 else 21)

        if not fc_sub.empty:
            hyb = fc_sub[fc_sub["Model"] == "Hybrid LSTM-XGBoost"].sort_values("Horizon (hari)")
            lstm = fc_sub[fc_sub["Model"] == "LSTM"].sort_values("Horizon (hari)")
            xgb = fc_sub[fc_sub["Model"] == "XGBoost"].sort_values("Horizon (hari)")

            last_end = hyb.iloc[-1]
            m1, m2, m3, m4 = st.columns(4)
            render_kpi_card(m1, "Harga Acuan (Aktual)", fmt_rp(last_end["Harga acuan (Rp)"]), str(last_end["Tanggal acuan"]), "PIHPS")
            render_kpi_card(m2, f"Hybrid ({hor_p}H)", fmt_rp(last_end["Prediksi (Rp)"]), f"Perubahan: {last_end['Perubahan (%)']:+.2f}%", "UTAMA")
            render_kpi_card(m3, "Batas Bawah 80%", fmt_rp(last_end["Batas bawah 80% (Rp)"]), "Confidence Interval", "LOWER")
            render_kpi_card(m4, "Batas Atas 80%", fmt_rp(last_end["Batas atas 80% (Rp)"]), "Confidence Interval", "UPPER", variant="warn")

            fig_p = go.Figure()
            fig_p.add_trace(go.Scatter(
                x=hist_tail["tanggal"].dt.strftime("%Y-%m-%d"),
                y=hist_tail["harga"],
                name="Harga Aktual Riil",
                line=dict(color="#16a34a", width=3),
            ))
            last_x = hist_tail["tanggal"].dt.strftime("%Y-%m-%d").iloc[-1]
            last_y = float(hist_tail["harga"].iloc[-1])

            fig_p.add_trace(go.Scatter(
                x=[last_x] + hyb["Tanggal target"].tolist(),
                y=[last_y] + hyb["Prediksi (Rp)"].tolist(),
                name="Hybrid (LSTM-XGBoost)",
                line=dict(color="#7c3aed", width=3),
                mode="lines+markers",
            ))
            fig_p.add_trace(go.Scatter(
                x=[last_x] + lstm["Tanggal target"].tolist(),
                y=[last_y] + lstm["Prediksi (Rp)"].tolist(),
                name="LSTM",
                line=dict(color="#a855f7", dash="dash"),
            ))
            fig_p.add_trace(go.Scatter(
                x=[last_x] + xgb["Tanggal target"].tolist(),
                y=[last_y] + xgb["Prediksi (Rp)"].tolist(),
                name="XGBoost",
                line=dict(color="#0284c7", dash="dot"),
            ))
            fig_p.update_layout(
                title=f"Proyeksi Harga {kom_p} (Horizon s.d. {hor_p} Hari) — Geser / Zoom Slider di Bawah",
                xaxis_rangeslider_visible=True,
                hovermode="x unified",
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
            )
            st.plotly_chart(fig_p, width="stretch")
            st.dataframe(fc_sub, width="stretch", hide_index=True)

    with tab_eval:
        eval_sub = df_eval[(df_eval["Komoditas"] == kom_p) & (df_eval["Horizon"] == hor_p)].sort_values("MAPE (%)")
        st.subheader(f"Metrik Evaluasi Model — {kom_p} (Horizon {hor_p} Hari)")
        st.dataframe(eval_sub, width="stretch", hide_index=True)

        bt_sub = df_test[(df_test["nama_komoditas"] == kom_p) & (df_test["horizon"] == hor_p)].sort_values("tanggal_target").tail(90)
        if not bt_sub.empty:
            fig_bt = px.line(
                bt_sub,
                x="tanggal_target",
                y=["harga_aktual", "prediksi_Hybrid LSTM-XGBoost", "prediksi_LSTM", "prediksi_XGBoost", "prediksi_Naive"],
                title=f"Backtest Data Uji: Aktual vs Prediksi ({kom_p}, Horizon {hor_p} Hari)",
            )
            fig_bt.update_layout(hovermode="x unified", plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
            st.plotly_chart(fig_bt, width="stretch")


# ===========================================================================
# 6. SISTEM EARLY WARNING
# ===========================================================================
elif menu == "Sistem Early Warning":
    st.markdown("### Sistem Early Warning Harga Pangan")
    st.caption(f"Ambang batas aktif: Waspada >= {st.session_state.ew_waspada}% | Tekanan Tinggi >= {st.session_state.ew_tinggi}%")

    ew_df = df_summary.copy()
    e1, e2, e3, e4 = st.columns(4)
    render_kpi_card(e1, "Normal", str((ew_df["Status"] == "NORMAL").sum()), "Pergerakan stabil", "AMAN")
    render_kpi_card(e2, "Waspada", str((ew_df["Status"] == "WASPADA").sum()), f">= {st.session_state.ew_waspada}%", "PANTAU", variant="warn")
    render_kpi_card(e3, "Tekanan Tinggi", str((ew_df["Status"] == "TEKANAN").sum()), f">= {st.session_state.ew_tinggi}%", "INTERVENSI", variant="danger")
    render_kpi_card(e4, "Penurunan", str((ew_df["Status"] == "PENURUNAN").sum()), f"<= -{st.session_state.ew_waspada}%", "TURUN")

    ew_disp = ew_df[["Komoditas", "Kategori", "Harga Terakhir", "Perubahan 1H (%)", "Perubahan 7H (%)", "Status"]].copy()
    ew_disp["Harga Terakhir"] = ew_disp["Harga Terakhir"].apply(fmt_rp)
    ew_disp["Perubahan 1H (%)"] = ew_disp["Perubahan 1H (%)"].map(lambda x: f"{x:+.2f}%")
    ew_disp["Perubahan 7H (%)"] = ew_disp["Perubahan 7H (%)"].map(lambda x: f"{x:+.2f}%")
    st.dataframe(ew_disp, width="stretch", hide_index=True)


# ===========================================================================
# 7. MANAJEMEN AKUN (KHUSUS ADMIN PEMDA)
# ===========================================================================
elif menu == "Manajemen Akun (Admin)" and is_admin:
    st.markdown("### Manajemen Akun Pengguna — Pemerintah Daerah")
    u_rows = [
        {"Username": k, "Email": v["email"], "Role": v["role"], "Tipe": v["label"], "Status": "Aktif" if v["active"] else "Nonaktif"}
        for k, v in st.session_state.users_db.items()
    ]
    st.dataframe(pd.DataFrame(u_rows), width="stretch", hide_index=True)

    with st.form("add_user_admin"):
        st.subheader("Tambah Akun Baru")
        nu = st.text_input("Username")
        ne = st.text_input("Email")
        npw = st.text_input("Password", type="password")
        nt = st.selectbox("Tipe Pengguna", ["Analis & Peneliti", "Pelaku Usaha Pangan", "Masyarakat Umum", "Pemerintah Daerah"])
        if st.form_submit_button("Simpan Akun", type="primary"):
            if len(nu.strip()) >= 3 and len(npw) >= 6:
                st.session_state.users_db[nu.strip().lower()] = {
                    "pass": npw,
                    "role": "admin" if nt == "Pemerintah Daerah" else "user",
                    "email": ne.strip() or f"{nu.strip().lower()}@foodprice.local",
                    "label": nt,
                    "active": True,
                }
                st.success(f"Akun {nu} berhasil ditambahkan.")
                st.rerun()


# ===========================================================================
# 8. PARAMETER SISTEM (KHUSUS ADMIN PEMDA)
# ===========================================================================
elif menu == "Parameter Sistem (Admin)" and is_admin:
    st.markdown("### Parameter Sistem — Pemerintah Daerah")
    with st.form("ew_admin_form"):
        w = st.slider("Ambang Batas Waspada (%)", 1.0, 15.0, float(st.session_state.ew_waspada), 0.5)
        t = st.slider("Ambang Batas Tekanan Tinggi (%)", 5.0, 30.0, float(st.session_state.ew_tinggi), 0.5)
        if st.form_submit_button("Simpan Parameter", type="primary"):
            st.session_state.ew_waspada = w
            st.session_state.ew_tinggi = t
            st.success(f"Parameter diperbarui: Waspada >= {w}%, Tinggi >= {t}%.")
