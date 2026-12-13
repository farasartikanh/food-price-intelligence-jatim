"""
Food Price Intelligence System — Versi Streamlit
Provinsi Jawa Timur (Data Aktual PIHPS & Output Modeling Google Colab)
"""
from pathlib import Path
from datetime import timedelta
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Konfigurasi Halaman
# ---------------------------------------------------------------------------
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

SATUAN_MAP = {"Minyak Goreng Kemasan Bermerk 1": "liter"}
HORIZON_OPTIONS = [3, 7, 14, 30, 90, 365]


def get_satuan(kom: str) -> str:
    return SATUAN_MAP.get(kom, "kg")


def fmt_rp(val) -> str:
    if val is None or pd.isna(val):
        return "-"
    return f"Rp {round(float(val)):,}".replace(",", ".")


def norm_kom(name: str) -> str:
    s = str(name).strip()
    return "Daging Sapi Kualitas I" if s == "Daging Sapi Kualitas 1" else s


# ---------------------------------------------------------------------------
# Loader Data Asli (Cached)
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Sidebar — Logo, Profil Pengguna, Navigasi
# ---------------------------------------------------------------------------
with st.sidebar:
    col_l, col_t = st.columns([1, 3])
    with col_l:
        if LOGO_WEB.exists():
            st.image(str(LOGO_WEB), width=52)
    with col_t:
        st.markdown("**Food Price Intelligence**")
        st.caption("Provinsi Jawa Timur · PIHPS")

    st.divider()

    peran = st.selectbox(
        "Profil Akses",
        [
            "Pemerintah Daerah (Admin)",
            "Analis & Peneliti",
            "Pelaku Usaha Pangan",
            "Masyarakat Umum (Tamu)",
        ],
    )
    if "Pemerintah Daerah" in peran and LOGO_PEMDA.exists():
        c_p1, c_p2 = st.columns([1, 4])
        with c_p1:
            st.image(str(LOGO_PEMDA), width=32)
        with c_p2:
            st.caption("Pemprov Jawa Timur · Akses Penuh")

    st.divider()

    menu = st.radio(
        "Navigasi Utama",
        [
            "Dashboard Eksekutif",
            "Business Intelligence",
            "Analisis Historis",
            "Disparitas & Komparasi",
            "Prediksi & Evaluasi Model",
            "Sistem Early Warning",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.caption(
        f"Data Aktual: {MIN_DATE.strftime('%d %b %Y')} – {MAX_DATE.strftime('%d %b %Y')}\n"
        f"Total Observasi: {len(df_prices):,} baris (0 dummy)".replace(",", ".")
    )


# ---------------------------------------------------------------------------
# Helper Ringkasan Terbaru
# ---------------------------------------------------------------------------
def build_latest_summary():
    rows = []
    for k in KOMODITAS_LIST:
        sub = df_prices[df_prices["komoditas"] == k].sort_values("tanggal")
        last_p = float(sub["harga"].iloc[-1])
        prev_1 = float(sub["harga"].iloc[-2]) if len(sub) > 1 else last_p
        prev_7 = float(sub["harga"].iloc[-6]) if len(sub) > 6 else prev_1
        pct_1 = ((last_p - prev_1) / prev_1) * 100 if prev_1 else 0.0
        pct_7 = ((last_p - prev_7) / prev_7) * 100 if prev_7 else 0.0
        rows.append({
            "Komoditas": k,
            "Satuan": get_satuan(k),
            "Harga Terakhir": last_p,
            "Perubahan 1H (%)": round(pct_1, 2),
            "Perubahan 7H (%)": round(pct_7, 2),
        })
    return pd.DataFrame(rows)


df_summary = build_latest_summary()


# ===========================================================================
# 1. DASHBOARD EKSEKUTIF
# ===========================================================================
if menu == "Dashboard Eksekutif":
    st.title("Dashboard Eksekutif — Provinsi Jawa Timur")
    st.caption(f"Pemantauan 10 Komoditas Strategis · Data Aktual PIHPS s.d. {MAX_DATE.strftime('%d %B %Y')}")

    top_mover = df_summary.loc[df_summary["Perubahan 7H (%)"].abs().idxmax()]
    n_waspada = int((df_summary["Perubahan 7H (%)"].abs() >= 5.0).sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Komoditas Terpantau", "10 Item", "Jawa Timur")
    c2.metric("Anomali / Waspada (>=5%)", f"{n_waspada} Item", "Evaluasi 7 Hari")
    c3.metric("Pergerakan Terbesar", top_mover["Komoditas"], f"{top_mover['Perubahan 7H (%)']:+.2f}%")
    c4.metric("Integritas Basis Data", "Data Aktual", "14.730 Baris PIHPS")

    st.subheader("Ringkasan Harga Pasar Tradisional Jawa Timur")
    sort_opt = st.radio(
        "Urutkan berdasarkan:",
        ["Perpindahan Terbesar", "Nama Komoditas"],
        horizontal=True,
    )
    disp = df_summary.copy()
    if sort_opt == "Perpindahan Terbesar":
        disp = disp.reindex(disp["Perubahan 7H (%)"].abs().sort_values(ascending=False).index)
    else:
        disp = disp.sort_values("Komoditas")

    disp_fmt = disp.copy()
    disp_fmt["Harga Terakhir"] = disp_fmt["Harga Terakhir"].apply(fmt_rp)
    disp_fmt["Perubahan 1H (%)"] = disp_fmt["Perubahan 1H (%)"].map(lambda x: f"{x:+.2f}%")
    disp_fmt["Perubahan 7H (%)"] = disp_fmt["Perubahan 7H (%)"].map(lambda x: f"{x:+.2f}%")
    st.dataframe(disp_fmt, width="stretch", hide_index=True)

    st.subheader("Kurva Dinamika Historis (Jawa Timur)")
    col_k, col_d = st.columns([2, 1])
    with col_k:
        kom_dash = st.selectbox("Pilih Komoditas", KOMODITAS_LIST, key="dash_kom")
    with col_d:
        hari_dash = st.radio("Rentang Waktu", [7, 30], horizontal=True, format_func=lambda x: f"{x} Hari")

    sub_dash = df_prices[
        (df_prices["komoditas"] == kom_dash)
        & (df_prices["tanggal"] >= MAX_DATE - timedelta(days=hari_dash))
    ]
    fig = px.area(
        sub_dash,
        x="tanggal",
        y="harga",
        title=f"Kurva Dinamika Historis {hari_dash} Hari — {kom_dash}",
        labels={"tanggal": "Tanggal", "harga": f"Harga (Rp/{get_satuan(kom_dash)})"},
        color_discrete_sequence=["#059669"],
    )
    fig.update_layout(hovermode="x unified", margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, width="stretch")


# ===========================================================================
# 2. BUSINESS INTELLIGENCE
# ===========================================================================
elif menu == "Business Intelligence":
    st.title("Business Intelligence Harga Pangan Jawa Timur")
    st.caption("Periode: Jan 2021 – Sep 2026 | Satuan: Rp/kg (Minyak Goreng: Rp/liter)")

    tab_avg, tab_vol = st.tabs(["Tingkat Harga Rata-Rata", "Indeks Disparitas & Volatilitas"])

    with tab_avg:
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            mode_sapi = st.radio(
                "Filter Cakupan Komoditas",
                ["Semua (10)", "Tanpa D. Sapi (9)"],
                horizontal=True,
            )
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
        fig_bar.add_hline(
            y=grand_avg,
            line_dash="dash",
            line_color="#D97706",
            annotation_text=f"Garis Acuan ({fmt_rp(grand_avg)})",
        )
        fig_bar.update_layout(xaxis_title="", yaxis_title="Harga Rata-rata (Rp)")
        st.plotly_chart(fig_bar, width="stretch")

        st.info(
            "Grafik ini menampilkan rata-rata harga nominal periode penuh (Jan 2021 – Sep 2026), bukan lonjakan sesaat. "
            "Daging Sapi Kualitas I berada paling atas karena struktur harga per kg-nya memang lebih tinggi. "
            "Gunakan opsi **Tanpa D. Sapi (9)** untuk melihat perbedaan 9 komoditas lainnya lebih jelas."
        )

    with tab_vol:
        st.subheader("Statistik Deskriptif & Volatilitas (Output Modeling)")
        fig_cv = px.bar(
            df_vol.sort_values("CV (%)", ascending=True),
            x="CV (%)",
            y="nama_komoditas",
            orientation="h",
            color="CV (%)",
            color_continuous_scale="YlOrRd",
            title="Peringkat Volatilitas Harga (Coefficient of Variation %)",
        )
        st.plotly_chart(fig_cv, width="stretch")
        st.dataframe(df_vol, width="stretch", hide_index=True)

        st.subheader("Dampak Periode Hari Besar Keagamaan Nasional (%)")
        st.dataframe(df_hb, width="stretch", hide_index=True)


# ===========================================================================
# 3. ANALISIS HISTORIS
# ===========================================================================
elif menu == "Analisis Historis":
    st.title("Analisis Historis Harga — Jawa Timur")

    c_k, c_r = st.columns([2, 2])
    with c_k:
        kom_h = st.selectbox("Pilih Komoditas", KOMODITAS_LIST, key="hist_kom")
    with c_r:
        rentang_h = st.selectbox("Rentang Waktu", [7, 30, 90, 180, 365], index=1, format_func=lambda x: f"{x} Hari")

    sub_h = df_prices[
        (df_prices["komoditas"] == kom_h)
        & (df_prices["tanggal"] >= MAX_DATE - timedelta(days=rentang_h))
    ].copy()
    sub_h["perubahan_pct"] = sub_h["harga"].pct_change().fillna(0) * 100

    # 5 Kartu Statistik (tanpa Median)
    s1, s2, s3, s4, s5 = st.columns(5)
    s1.metric("Rata-rata", fmt_rp(sub_h["harga"].mean()))
    s2.metric("Harga Terendah", fmt_rp(sub_h["harga"].min()))
    s3.metric("Harga Tertinggi", fmt_rp(sub_h["harga"].max()))
    s4.metric("Standar Deviasi", fmt_rp(sub_h["harga"].std()))
    s5.metric("Total Observasi", f"{len(sub_h)} Hari")

    fig_h = px.area(
        sub_h,
        x="tanggal",
        y="harga",
        title=f"Pergerakan Harga Historis — {kom_h} ({rentang_h} Hari)",
        color_discrete_sequence=["#059669"],
    )
    st.plotly_chart(fig_h, width="stretch")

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
    st.title("Disparitas & Komparasi — Provinsi Jawa Timur")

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
            fig_c.update_layout(hovermode="x unified")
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
        st.plotly_chart(fig_y, width="stretch")
        st.dataframe(agg_y, width="stretch", hide_index=True)


# ===========================================================================
# 5. PREDIKSI & EVALUASI MODEL
# ===========================================================================
elif menu == "Prediksi & Evaluasi Model":
    st.title("Prediksi & Evaluasi Model (Output Asli Penelitian)")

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
            m1.metric("Harga Acuan (Aktual)", fmt_rp(last_end["Harga acuan (Rp)"]), str(last_end["Tanggal acuan"]))
            m2.metric(f"Hybrid ({hor_p}H)", fmt_rp(last_end["Prediksi (Rp)"]), f"{last_end['Perubahan (%)']:+.2f}%")
            m3.metric("Batas Bawah 80%", fmt_rp(last_end["Batas bawah 80% (Rp)"]))
            m4.metric("Batas Atas 80%", fmt_rp(last_end["Batas atas 80% (Rp)"]))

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
                title=f"Proyeksi Harga {kom_p} (Horizon s.d. {hor_p} Hari) — Geser / Zoom Grafik",
                xaxis_rangeslider_visible=True,
                hovermode="x unified",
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
            fig_bt.update_layout(hovermode="x unified")
            st.plotly_chart(fig_bt, width="stretch")


# ===========================================================================
# 6. SISTEM EARLY WARNING
# ===========================================================================
elif menu == "Sistem Early Warning":
    st.title("Sistem Early Warning Harga Pangan")
    cw1, cw2 = st.columns(2)
    with cw1:
        t_waspada = st.slider("Ambang Batas Waspada (%)", 1.0, 15.0, 5.0, 0.5)
    with cw2:
        t_tinggi = st.slider("Ambang Batas Tekanan Tinggi (%)", 5.0, 30.0, 10.0, 0.5)

    ew_df = df_summary.copy()

    def classify(pct):
        if pct >= t_tinggi:
            return "TEKANAN TINGGI"
        if pct >= t_waspada:
            return "WASPADA"
        if pct <= -t_waspada:
            return "PENURUNAN"
        return "NORMAL"

    ew_df["Status"] = ew_df["Perubahan 7H (%)"].apply(classify)
    ew_df["Harga Terakhir"] = ew_df["Harga Terakhir"].apply(fmt_rp)
    st.dataframe(ew_df, width="stretch", hide_index=True)
