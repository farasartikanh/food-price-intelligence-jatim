import { useState, useEffect } from 'react'
import { predictionApi } from '../api/predictionAdminApi'
import { KOMODITAS_LIST, MODEL_COLORS, PROVINSI_UTAMA, getSatuan } from '../constants'
import { formatRupiah, formatPersen } from '../utils/formatRupiah'
import { formatTanggal } from '../utils/formatDate'
import LoadingSpinner from '../components/common/LoadingSpinner'
import {
  TrendingUp, TrendingDown, Minus, BarChart2, Award,
  Info, CheckCircle2, AlertCircle, Calendar, ShieldCheck, LineChartIcon, Sparkles
} from 'lucide-react'
import {
  LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Legend, Brush
} from 'recharts'
import clsx from 'clsx'

const HORIZON_OPTIONS = [
  { value: 3, label: '3 Hari ke Depan', desc: 'Sangat Akurat (Operasional Harian)' },
  { value: 7, label: '7 Hari (1 Minggu)', desc: 'Tinggi (Logistik Mingguan)' },
  { value: 14, label: '14 Hari (2 Minggu)', desc: 'Tinggi-Menengah (Operasional Dua Mingguan)' },
  { value: 30, label: '30 Hari (1 Bulan)', desc: 'Baik (Perencanaan Pasokan Bulanan)' },
  { value: 90, label: '90 Hari (3 Bulan)', desc: 'Tren Umum (Kebijakan & Musiman)' },
  { value: 365, label: '365 Hari (1 Tahun)', desc: 'Proyeksi Tahunan (Perencanaan Jangka Panjang)' },
]

export default function PredictionPage() {
  const [komoditas, setKomoditas] = useState(KOMODITAS_LIST[0])
  const [horizonHari, setHorizonHari] = useState(7)
  const [activeTab, setActiveTab] = useState('proyeksi') // 'proyeksi' | 'evaluasi'

  // State Proyeksi Multi-Horizon
  const [forecastData, setForecastData] = useState(null)
  const [loadingForecast, setLoadingForecast] = useState(true)

  // State Evaluasi Backtest t+1
  const [backtestData, setBacktestData] = useState(null)
  const [metrics, setMetrics] = useState([])
  const [loadingBacktest, setLoadingBacktest] = useState(false)

  // Ambil data proyeksi masa depan multi-step
  const fetchForecast = async () => {
    setLoadingForecast(true)
    try {
      const res = await predictionApi.getMultiStepForecast({
        komoditas,
        wilayah: PROVINSI_UTAMA,
        horizon_hari: horizonHari,
        history_days: horizonHari >= 90 ? 60 : horizonHari > 30 ? 30 : 14,
      })
      setForecastData(res.data)
    } catch (e) {
      console.error('Gagal mengambil data proyeksi:', e)
    } finally {
      setLoadingForecast(false)
    }
  }

  // Ambil data evaluasi historis & metrik model sesuai horizon
  const fetchBacktestAndMetrics = async () => {
    setLoadingBacktest(true)
    try {
      const [compRes, metricRes] = await Promise.all([
        predictionApi.getPredictionComparison({ komoditas, wilayah: PROVINSI_UTAMA, horizon: horizonHari, rentang_hari: 90 }),
        predictionApi.getModelMetrics({ komoditas, wilayah: PROVINSI_UTAMA, horizon: horizonHari }),
      ])
      setBacktestData(compRes.data)
      setMetrics(metricRes.data?.data || [])
    } catch (e) {
      console.error('Gagal mengambil metrik evaluasi:', e)
    } finally {
      setLoadingBacktest(false)
    }
  }

  useEffect(() => {
    fetchForecast()
    fetchBacktestAndMetrics()
  }, [komoditas, horizonHari])

  const satuan = getSatuan(komoditas)
  const ringkasan = forecastData?.ringkasan || {}
  const bestModel = [...metrics].sort((a, b) => (a.mape || 999) - (b.mape || 999))[0]

  // Hitung persentase dan warna tren
  const pctChange = ringkasan.perubahan_akhir_pct || 0
  const isNaik = pctChange > 0.5
  const isTurun = pctChange < -0.5

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Header & Filter Terintegrasi */}
      <div className="card">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4 pb-4 border-b border-gray-100">
          <div>
            <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
              <LineChartIcon className="w-6 h-6 text-slate-600" />
              <span>Analisis Prediksi &amp; Proyeksi Harga Pangan</span>
            </h1>
            <p className="text-xs text-gray-500 mt-1">
              Peramalan multi-horizon masa depan dengan arsitektur <strong>Hybrid LSTM-XGBoost</strong> untuk Provinsi Jawa Timur
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3 w-full lg:w-auto">
            {/* Filter Komoditas */}
            <div className="flex-1 sm:flex-initial">
              <label className="text-[10px] font-bold text-gray-500 uppercase tracking-wider block mb-1">
                Komoditas:
              </label>
              <select
                value={komoditas}
                onChange={(e) => setKomoditas(e.target.value)}
                className="input-field text-xs font-semibold w-full sm:w-44 py-2"
              >
                {KOMODITAS_LIST.map((k) => (
                  <option key={k} value={k}>{k}</option>
                ))}
              </select>
            </div>

            {/* Filter Horizon Prediksi */}
            <div className="flex-1 sm:flex-initial">
              <label className="text-[10px] font-bold text-purple-700 uppercase tracking-wider block mb-1 flex items-center gap-1">
                <Calendar className="w-3 h-3 text-purple-600" /> Horizon Prediksi:
              </label>
              <select
                value={horizonHari}
                onChange={(e) => setHorizonHari(Number(e.target.value))}
                className="input-field text-xs font-bold text-purple-900 bg-purple-50/60 border-purple-300 w-full sm:w-48 py-2 focus:ring-purple-400"
              >
                {HORIZON_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    🔹 {opt.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Tab Pilihan Mode Tampilan */}
        <div className="flex items-center gap-2 mt-3 text-xs">
          <button
            onClick={() => setActiveTab('proyeksi')}
            className={clsx(
              'px-3.5 py-1.5 rounded-lg font-bold transition-all flex items-center gap-1.5',
              activeTab === 'proyeksi'
                ? 'bg-purple-600 text-white shadow-sm'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            )}
          >
            <BarChart2 className="w-3.5 h-3.5" />
            Proyeksi Masa Depan ({horizonHari} Hari)
          </button>
          <button
            onClick={() => setActiveTab('evaluasi')}
            className={clsx(
              'px-3.5 py-1.5 rounded-lg font-bold transition-all flex items-center gap-1.5',
              activeTab === 'evaluasi'
                ? 'bg-slate-700 text-white shadow-sm'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            )}
          >
            <CheckCircle2 className="w-3.5 h-3.5" />
            Evaluasi Model &amp; Metrik Akurasi (Horizon {horizonHari} Hari)
          </button>
        </div>
      </div>

      {activeTab === 'proyeksi' ? (
        /* ========================================================================= */
        /* TAB 1: PROYEKSI MULTI-HORIZON MASA DEPAN                                   */
        /* ========================================================================= */
        loadingForecast ? (
          <LoadingSpinner text={`Menghitung proyeksi harga ${horizonHari} hari ke depan dengan model Hybrid LSTM-XGBoost...`} />
        ) : (
          <div className="space-y-6">
            {/* Kartu Ringkasan Hasil Prediksi Horizon Terpilih */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {/* Kartu 1: Model Utama Hybrid LSTM-XGBoost */}
              <div className="card relative overflow-hidden border-2 border-purple-500 shadow-sm bg-gradient-to-br from-white to-purple-50/30">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[11px] font-extrabold text-purple-700 uppercase tracking-wider flex items-center gap-1">
                    <Sparkles className="w-3.5 h-3.5" /> Model Utama (Hybrid)
                  </span>
                  <span className="bg-purple-600 text-white text-[9px] font-black px-2 py-0.5 rounded-full">
                    LSTM + XGBoost
                  </span>
                </div>
                <p className="text-2xl font-black text-gray-900 mt-2">
                  {formatRupiah(ringkasan.estimasi_akhir_hybrid, satuan)}
                </p>
                <div className="flex items-center gap-1.5 mt-2 text-xs font-semibold">
                  {isNaik ? (
                    <span className="text-red-600 flex items-center gap-0.5">
                      <TrendingUp className="w-3.5 h-3.5" /> +{formatPersen(pctChange)} (+{formatRupiah(ringkasan.selisih_akhir_rp)})
                    </span>
                  ) : isTurun ? (
                    <span className="text-emerald-600 flex items-center gap-0.5">
                      <TrendingDown className="w-3.5 h-3.5" /> {formatPersen(pctChange)} ({formatRupiah(ringkasan.selisih_akhir_rp)})
                    </span>
                  ) : (
                    <span className="text-gray-500 flex items-center gap-0.5">
                      <Minus className="w-3.5 h-3.5" /> Stabil ({formatPersen(pctChange)})
                    </span>
                  )}
                </div>
                <p className="text-[10px] text-gray-400 mt-1">
                  Target: {ringkasan.tanggal_target_akhir ? formatTanggal(ringkasan.tanggal_target_akhir) : '-'} (Hari ke-{horizonHari})
                </p>
              </div>

              {/* Kartu 2: Rentang Toleransi / Confidence Interval 80% */}
              <div className="card border border-blue-200 bg-gradient-to-br from-white to-blue-50/30">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[11px] font-extrabold text-blue-700 uppercase tracking-wider flex items-center gap-1">
                    <ShieldCheck className="w-3.5 h-3.5" /> Rentang Toleransi (80% CI)
                  </span>
                </div>
                <p className="text-xs text-gray-500 mt-1">Batas Fluktuasi Pasar yang Wajar:</p>
                <div className="mt-2 space-y-1">
                  <div className="flex justify-between text-xs">
                    <span className="text-gray-500">Batas Bawah:</span>
                    <span className="font-bold text-gray-800">{formatRupiah(ringkasan.rentang_bawah)}</span>
                  </div>
                  <div className="flex justify-between text-xs">
                    <span className="text-gray-500">Batas Atas:</span>
                    <span className="font-bold text-gray-800">{formatRupiah(ringkasan.rentang_atas)}</span>
                  </div>
                </div>
                <p className="text-[10px] text-blue-600 mt-2 font-medium">
                  Toleransi risiko volatilitas bertambah seiring panjangnya horizon waktu.
                </p>
              </div>

              {/* Kartu 3: Komparasi Model Tunggal (LSTM vs XGBoost) */}
              <div className="card border border-gray-200">
                <span className="text-[11px] font-extrabold text-gray-600 uppercase tracking-wider block mb-2">
                  Komparasi Model Tunggal
                </span>
                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-purple-700 font-semibold flex items-center gap-1">
                      <span className="w-2 h-2 rounded-full bg-purple-600"></span> LSTM:
                    </span>
                    <span className="font-bold text-gray-800">{formatRupiah(ringkasan.estimasi_akhir_lstm)}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sky-700 font-semibold flex items-center gap-1">
                      <span className="w-2 h-2 rounded-full bg-sky-500"></span> XGBoost:
                    </span>
                    <span className="font-bold text-gray-800">{formatRupiah(ringkasan.estimasi_akhir_xgboost)}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-400 font-semibold flex items-center gap-1">
                      <span className="w-2 h-2 rounded-full bg-gray-400"></span> Naive:
                    </span>
                    <span className="font-bold text-gray-600">{formatRupiah(ringkasan.estimasi_akhir_naive)}</span>
                  </div>
                </div>
              </div>

              {/* Kartu 4: Posisi Harga Saat Ini */}
              <div className="card border border-gray-200 bg-gray-50/50">
                <span className="text-[11px] font-extrabold text-gray-500 uppercase tracking-wider block mb-1">
                  Titik Acuan Terakhir (Aktual)
                </span>
                <p className="text-2xl font-black text-gray-800 mt-2">
                  {formatRupiah(ringkasan.harga_saat_ini, satuan)}
                </p>
                <p className="text-[11px] text-gray-500 mt-1">
                  Per tanggal: {ringkasan.tanggal_acuan ? formatTanggal(ringkasan.tanggal_acuan) : '-'}
                </p>
                <div className="mt-2 inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">
                  <CheckCircle2 className="w-3 h-3" /> Data Aktual PIHPS Jatim
                </div>
              </div>
            </div>

            {/* Grafik Garis Proyeksi Multi-Step */}
            <div className="card">
              <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 mb-3">
                <div>
                  <h3 className="section-title flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-purple-600" />
                    Grafik Proyeksi Harga: Riwayat Aktual & Masa Depan ({horizonHari} Hari)
                  </h3>
                  <p className="text-xs text-gray-500 mt-0.5">
                    Garis hijau adalah data riil historis. Garis tebal ungu merupakan estimasi Hybrid LSTM-XGBoost dengan rentang toleransi Confidence Interval.
                  </p>
                </div>
              </div>

              <ResponsiveContainer width="100%" height={400}>
                <LineChart
                  data={forecastData?.chart_data || []}
                  margin={{ top: 15, right: 25, bottom: 10, left: 15 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis
                    dataKey="tanggal_label"
                    tick={{ fontSize: 10, fill: '#6b7280' }}
                  />
                  <YAxis
                    domain={['auto', 'auto']}
                    tick={{ fontSize: 10, fill: '#6b7280' }}
                    tickFormatter={(v) => `Rp${(v / 1000).toFixed(0)}k`}
                  />
                  <Tooltip
                    formatter={(v, name) => [v ? formatRupiah(v) : '-', name]}
                    labelFormatter={(label) => `Tanggal: ${label}`}
                  />
                  <Legend />
                  <Brush
                    dataKey="tanggal_label"
                    height={28}
                    stroke="#7c3aed"
                    fill="#f5f3ff"
                    travellerWidth={10}
                  />

                  {/* Garis Aktual */}
                  <Line
                    type="monotone"
                    dataKey="aktual"
                    name="Harga Aktual Riil"
                    stroke="#16a34a"
                    strokeWidth={3}
                    dot={{ r: 3 }}
                    connectNulls={false}
                  />

                  {/* Garis Proyeksi Utama: Hybrid LSTM-XGBoost */}
                  <Line
                    type="monotone"
                    dataKey="Hybrid"
                    name="Hybrid (LSTM-XGBoost)"
                    stroke="#7c3aed"
                    strokeWidth={3}
                    dot={false}
                    connectNulls={true}
                  />

                  {/* Model LSTM */}
                  <Line
                    type="monotone"
                    dataKey="LSTM"
                    name="LSTM Murni"
                    stroke="#a855f7"
                    strokeWidth={1.5}
                    strokeDasharray="4 4"
                    dot={false}
                    connectNulls={true}
                  />

                  {/* Model XGBoost */}
                  <Line
                    type="monotone"
                    dataKey="XGBoost"
                    name="XGBoost Murni"
                    stroke="#0284c7"
                    strokeWidth={1.5}
                    strokeDasharray="2 2"
                    dot={false}
                    connectNulls={true}
                  />

                  {/* Rentang Batas Atas & Bawah Toleransi */}
                  <Line
                    type="monotone"
                    dataKey="upper_bound"
                    name="Batas Atas (80% CI)"
                    stroke="#93c5fd"
                    strokeWidth={1}
                    strokeDasharray="3 3"
                    dot={false}
                    connectNulls={true}
                  />
                  <Line
                    type="monotone"
                    dataKey="lower_bound"
                    name="Batas Bawah (80% CI)"
                    stroke="#93c5fd"
                    strokeWidth={1}
                    strokeDasharray="3 3"
                    dot={false}
                    connectNulls={true}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>

            {/* Tabel Estimasi Harian Selama Horizon */}
            <div className="card">
              <div className="flex items-center justify-between mb-3">
                <h3 className="section-title flex items-center gap-2">
                  <Calendar className="w-4 h-4 text-purple-600" />
                  Rincian Tabel Proyeksi {horizonHari} Hari ke Depan
                </h3>
                <span className="text-xs text-gray-400">Satuan: Rupiah per {satuan}</span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-gray-100 bg-gray-50 text-gray-700 font-bold">
                      <th className="py-2.5 px-3">Hari ke-</th>
                      <th className="py-2.5 px-3">Tanggal Target</th>
                      <th className="py-2.5 px-3 text-purple-800 bg-purple-50/50">Prediksi Hybrid</th>
                      <th className="py-2.5 px-3">Model LSTM</th>
                      <th className="py-2.5 px-3">Model XGBoost</th>
                      <th className="py-2.5 px-3">Rentang Toleransi (Lower – Upper)</th>
                      <th className="py-2.5 px-3">Perubahan (%)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {(forecastData?.tabel_estimasi || []).map((row) => (
                      <tr key={row.step} className="hover:bg-purple-50/20">
                        <td className="py-2.5 px-3 font-semibold text-gray-500">t+{row.step}</td>
                        <td className="py-2.5 px-3 font-bold text-gray-800">{row.tanggal_label}</td>
                        <td className="py-2.5 px-3 font-extrabold text-purple-700 bg-purple-50/40">
                          {formatRupiah(row.harga_hybrid)}
                        </td>
                        <td className="py-2.5 px-3 font-medium text-gray-700">{formatRupiah(row.harga_lstm)}</td>
                        <td className="py-2.5 px-3 font-medium text-gray-700">{formatRupiah(row.harga_xgboost)}</td>
                        <td className="py-2.5 px-3 text-blue-700 font-mono text-[11px]">
                          {formatRupiah(row.lower_bound)} – {formatRupiah(row.upper_bound)}
                        </td>
                        <td className="py-2.5 px-3">
                          <span
                            className={clsx(
                              'px-2 py-0.5 rounded text-[10px] font-bold',
                              row.perubahan_pct > 0.5
                                ? 'bg-red-50 text-red-700'
                                : row.perubahan_pct < -0.5
                                ? 'bg-emerald-50 text-emerald-700'
                                : 'bg-gray-100 text-gray-700'
                            )}
                          >
                            {row.perubahan_pct > 0 ? `+${row.perubahan_pct}%` : `${row.perubahan_pct}%`}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )
      ) : (
        /* ========================================================================= */
        /* TAB 2: EVALUASI MODEL HISTORIS & METRIK (t+1)                              */
        /* ========================================================================= */
        loadingBacktest ? (
          <LoadingSpinner text="Memuat metrik evaluasi model..." />
        ) : (
          <div className="space-y-6">
            {/* Tabel Metrik Evaluasi Model Prediksi */}
            <div className="card">
              <div className="flex items-center justify-between mb-3">
                <h3 className="section-title">Tabel Metrik Evaluasi Model Prediksi ({komoditas} — Horizon {horizonHari} Hari)</h3>
                <span className="text-xs text-gray-400">Wilayah: {PROVINSI_UTAMA}</span>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-gray-100 bg-gray-50 text-gray-600 font-bold">
                      <th className="py-2.5 px-3">Model</th>
                      <th className="py-2.5 px-3">MAE (Rp)</th>
                      <th className="py-2.5 px-3">RMSE (Rp)</th>
                      <th className="py-2.5 px-3">MAPE (%)</th>
                      <th className="py-2.5 px-3">Akurasi Arah (%)</th>
                      <th className="py-2.5 px-3">Periode Evaluasi</th>
                      <th className="py-2.5 px-3">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {metrics.map((row) => {
                      const isBest = bestModel?.model === row.model
                      return (
                        <tr key={row.model} className="hover:bg-gray-50/50">
                          <td className="py-2.5 px-3 font-bold text-gray-800 flex items-center gap-1.5">
                            <span
                              className="w-2.5 h-2.5 rounded-full"
                              style={{ backgroundColor: MODEL_COLORS[row.model] || '#6b7280' }}
                            />
                            {row.model}
                            {isBest && (
                              <span className="bg-purple-100 text-purple-700 text-[10px] px-1.5 py-0.2 rounded font-bold ml-1">
                                Terbaik
                              </span>
                            )}
                          </td>
                          <td className="py-2.5 px-3 font-medium text-gray-700">{formatRupiah(row.mae)}</td>
                          <td className="py-2.5 px-3 font-medium text-gray-700">{formatRupiah(row.rmse)}</td>
                          <td className="py-2.5 px-3 font-bold text-purple-700">{row.mape != null ? `${row.mape}%` : '-'}</td>
                          <td className="py-2.5 px-3 font-medium text-gray-700">{row.akurasi_arah != null ? `${row.akurasi_arah}%` : '-'}</td>
                          <td className="py-2.5 px-3 text-gray-500">{row.periode_evaluasi || '-'}</td>
                          <td className="py-2.5 px-3">
                            <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                              Tervalidasi
                            </span>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              {/* Panduan Pembacaan Metrik */}
              <div className="mt-4 pt-3 border-t border-gray-100 grid grid-cols-1 md:grid-cols-4 gap-2 text-[11px] text-gray-500">
                <div><strong>MAE:</strong> Rata-rata selisih absolut nominal rupiah.</div>
                <div><strong>RMSE:</strong> Kesalahan kuadrat rata-rata yang peka fluktuasi besar.</div>
                <div><strong>MAPE (%):</strong> Rata-rata persentase error. Nilai &lt;5% dinilai sangat presisi.</div>
                <div><strong>Akurasi Arah (%):</strong> Ketepatan arah naik/turun harga prediksi vs aktual.</div>
              </div>
            </div>

            {/* Grafik Evaluasi Backtest: Aktual vs Prediksi Historis */}
            <div className="card">
              <div className="mb-2">
                <h3 className="section-title">Grafik Evaluasi Backtest: Harga Aktual vs Prediksi (Horizon {horizonHari} Hari, 90 Hari Terakhir)</h3>
                <p className="text-xs text-gray-400 mt-0.5">Komoditas: {komoditas} di Provinsi Jawa Timur</p>
              </div>
              <ResponsiveContainer width="100%" height={320}>
                <LineChart data={backtestData?.data || []} margin={{ top: 10, right: 20, bottom: 0, left: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="tanggal" tick={{ fontSize: 10, fill: '#9ca3af' }} tickFormatter={(v) => v.slice(5)} />
                  <YAxis tick={{ fontSize: 10, fill: '#9ca3af' }} tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`} />
                  <Tooltip
                    formatter={(v, name) => [v ? formatRupiah(v) : '-', name]}
                    labelFormatter={(l) => formatTanggal(l, true)}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="aktual"
                    name="Harga Aktual"
                    stroke="#16a34a"
                    strokeWidth={3}
                    dot={{ r: 2 }}
                  />
                  <Line
                    type="monotone"
                    dataKey="Hybrid LSTM-XGBoost"
                    name="Hybrid LSTM-XGBoost"
                    stroke="#db2777"
                    strokeWidth={2}
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="LSTM"
                    name="Prediksi LSTM"
                    stroke="#7c3aed"
                    strokeWidth={2}
                    strokeDasharray="4 4"
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="XGBoost"
                    name="Prediksi XGBoost"
                    stroke="#0284c7"
                    strokeWidth={2}
                    strokeDasharray="2 2"
                    dot={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="Naive"
                    name="Prediksi Naive"
                    stroke="#9ca3af"
                    strokeWidth={1.5}
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )
      )}
    </div>
  )
}
