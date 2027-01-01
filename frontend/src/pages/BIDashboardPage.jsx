import { useEffect, useState } from 'react'
import { useAuth } from '../auth/AuthContext'
import { dashboardApi } from '../api/dashboardApi'
import { KOMODITAS_COLORS, KOMODITAS_LIST, PROVINSI_UTAMA, getSatuan } from '../constants'
import { formatRupiah, formatPersen, formatAngkaPendek } from '../utils/formatRupiah'
import { formatTanggal } from '../utils/formatDate'
import LoadingSpinner from '../components/common/LoadingSpinner'
import {
  BarChart4, TrendingUp, TrendingDown, Package,
  Activity, ArrowUpRight, ArrowDownRight, Info, Sparkles, Download
} from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  Cell, LineChart, Line, Legend, AreaChart, Area, ReferenceLine, LabelList
} from 'recharts'
import clsx from 'clsx'

function MiniSparkline({ values = [], color = '#059669' }) {
  if (!values || values.length < 2) return null
  const min = Math.min(...values)
  const max = Math.max(...values)
  const range = max - min || 1
  const w = 88
  const h = 24
  const pts = values
    .map((v, i) => `${(i / (values.length - 1)) * w},${h - 3 - ((v - min) / range) * (h - 6)}`)
    .join(' ')
  return (
    <svg viewBox={`0 0 ${w} ${h}`} className="w-22 h-6 shrink-0">
      <polyline fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" points={pts} />
    </svg>
  )
}

function MetricBox({ label, value, sub, trend, badge, sparkValues, sparkColor, icon: Icon }) {
  return (
    <div className="card tabular-nums">
      <div className="flex items-center justify-between text-slate-500">
        <span className="text-[11px] font-bold uppercase tracking-wider font-mono">{label}</span>
        <div className="flex items-center gap-1.5">
          {badge && (
            <span className="px-2 py-0.5 rounded-full text-[9px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
              {badge}
            </span>
          )}
          <Icon className="w-4 h-4 text-slate-500" />
        </div>
      </div>
      <div className="flex items-end justify-between gap-2 mt-2">
        <p className="text-2xl font-black text-slate-900 font-mono tracking-tight tabular-nums truncate">{value}</p>
        {sparkValues && <MiniSparkline values={sparkValues} color={sparkColor} />}
      </div>
      {sub && <p className="text-xs text-slate-600 mt-0.5">{sub}</p>}
      {trend !== undefined && (
        <div className={clsx(
          'flex items-center gap-1 text-xs font-mono font-bold mt-2 pt-2 border-t border-slate-100 tabular-nums',
          trend > 0 ? 'text-amber-600' : trend < 0 ? 'text-emerald-600' : 'text-slate-500'
        )}>
          {trend > 0 ? <ArrowUpRight className="w-3.5 h-3.5" /> : trend < 0 ? <ArrowDownRight className="w-3.5 h-3.5" /> : null}
          {formatPersen(trend)} (30 Hari)
        </div>
      )}
    </div>
  )
}

function ChartTooltip({ active, payload, grandAvg }) {
  if (!active || !payload?.length) return null
  const d = payload[0]?.payload
  const isSapi = d?.komoditas?.includes('Daging Sapi')
  return (
    <div className="bg-white text-slate-800 shadow-xl rounded-xl px-4 py-3 border border-slate-200 text-xs font-sans max-w-xs tabular-nums">
      <p className="font-black text-emerald-700 mb-1.5 text-sm">{d?.komoditas}</p>
      <div className="flex items-center justify-between gap-4 py-0.5">
        <span className="text-slate-500">Rata-rata ({d?.satuan}):</span>
        <span className="font-bold font-mono text-slate-900 text-sm tabular-nums">{formatRupiah(d?.rata)}</span>
      </div>
      <div className="flex items-center justify-between gap-4 py-0.5 text-[11px] text-slate-600 font-mono">
        <span>Min – Maks:</span>
        <span className="tabular-nums">{formatRupiah(d?.min)} – {formatRupiah(d?.max)}</span>
      </div>
      <div className="flex items-center justify-between gap-4 py-0.5 text-[11px] text-amber-700 font-mono">
        <span>Volatilitas (Rentang/Rata):</span>
        <span className="font-bold tabular-nums">{d?.volPct}%</span>
      </div>
      <p className="mt-2 pt-1.5 border-t border-slate-100 text-[11px] text-slate-600 leading-snug">
        {isSapi
          ? 'Harga nominal per kg memang tertinggi karena struktur biaya ternak sapi, bukan lonjakan sesaat.'
          : d?.rata >= grandAvg
          ? `Di atas garis acuan rata-rata (${formatRupiah(grandAvg)}).`
          : `Di bawah garis acuan rata-rata (${formatRupiah(grandAvg)}).`}
      </p>
    </div>
  )
}

export default function BIDashboardPage() {
  const { isGuest } = useAuth()
  const [biStats, setBiStats] = useState(null)
  const [trends, setTrends] = useState({})
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')
  const [excludeSapi, setExcludeSapi] = useState(false)

  useEffect(() => {
    const fetchAll = async () => {
      setLoading(true)
      try {
        const biRes = await dashboardApi.getBiStats(PROVINSI_UTAMA)
        setBiStats(biRes.data)

        const trendPromises = KOMODITAS_LIST.slice(0, 6).map(k =>
          dashboardApi.getPriceTrend(PROVINSI_UTAMA, k, 90).then(r => ({ k, data: r.data.data }))
        )
        const results = await Promise.all(trendPromises)
        const trendMap = {}
        results.forEach(({ k, data }) => { trendMap[k] = data })
        setTrends(trendMap)
      } catch (e) {
        console.error(e)
      } finally {
        setLoading(false)
      }
    }
    fetchAll()
  }, [])

  if (loading) return <LoadingSpinner text="Memproses analitik Business Intelligence..." />
  if (!biStats) return <div className="text-center py-20 text-slate-400">Gagal memuat analitik BI.</div>

  const { harga_stats = [], top_kenaikan = [], top_penurunan = [], total_observasi, tanggal_mulai, tanggal_akhir } = biStats

  const filteredStats = excludeSapi
    ? harga_stats.filter(s => !s.komoditas.includes('Daging Sapi'))
    : harga_stats

  // Hitung rata-rata umum untuk garis pembanding
  const totalRata = filteredStats.reduce((acc, curr) => acc + (curr.harga_rata || 0), 0)
  const grandAvg = filteredStats.length > 0 ? Math.round(totalRata / filteredStats.length) : 0

  const chartData = filteredStats.map(s => {
    const volPct = s.harga_rata > 0 ? (((s.harga_max - s.harga_min) / s.harga_rata) * 100).toFixed(1) : '0.0'
    return {
      komoditas: s.komoditas,
      rata: s.harga_rata,
      min: s.harga_min,
      max: s.harga_max,
      satuan: getSatuan(s.komoditas),
      volPct,
      shortName: s.komoditas
        .replace('Minyak Goreng Kemasan Bermerk 1', 'Minyak Gg')
        .replace('Beras Kualitas Medium I', 'Beras Med')
        .replace('Gula Pasir Kualitas Premium', 'Gula Prem')
        .replace('Daging Ayam Ras Segar', 'D. Ayam')
        .replace('Daging Sapi Kualitas I', 'D. Sapi')
        .replace('Telur Ayam Ras Segar', 'T. Ayam')
        .replace('Bawang Putih', 'B. Putih')
        .replace('Bawang Merah', 'B. Merah'),
    }
  })

  const handleExportSummary = () => {
    const headers = ['Komoditas', 'Satuan', 'Rata-rata (Rp)', 'Minimum (Rp)', 'Maksimum (Rp)', 'Volatilitas Rentang (%)']
    const rows = chartData.map(d => [d.komoditas, d.satuan, d.rata, d.min, d.max, d.volPct])
    const csv = [headers.join(','), ...rows.map(r => r.join(','))].join('\n')
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'ringkasan_bi_pangan_jatim.csv'
    a.click()
  }

  const highestPriceItem = [...harga_stats].sort((a, b) => b.harga_rata - a.harga_rata)[0]
  const lowestPriceItem = [...harga_stats].sort((a, b) => a.harga_rata - b.harga_rata)[0]

  const radarData = harga_stats.map(s => {
    const range = s.harga_max - s.harga_min
    const volatilitas = s.harga_rata > 0 ? (range / s.harga_rata) * 100 : 0
    return {
      komoditas: s.komoditas,
      volatilitas: Math.round(volatilitas),
    }
  })
  const topVolatileItem = [...radarData].sort((a, b) => b.volatilitas - a.volatilitas)[0]

  // Multi line data
  const allDates = new Set()
  Object.values(trends).forEach(arr => arr.forEach(d => allDates.add(d.tanggal)))
  const sortedDates = Array.from(allDates).sort()
  const trendMultiData = sortedDates.slice(-60).map(date => {
    const row = { tanggal: date.slice(5) }
    Object.entries(trends).forEach(([k, arr]) => {
      const found = arr.find(d => d.tanggal === date)
      if (found) row[k] = found.harga
    })
    return row
  })

  const TABS = [
    { id: 'overview', label: 'Tingkat Harga Rata-Rata', icon: BarChart4 },
    { id: 'trend', label: 'Tren Dinamika Multi-Komoditas', icon: TrendingUp },
    { id: 'volatility', label: 'Indeks Disparitas & Volatilitas', icon: Activity },
  ]

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Header Banner — Food Price Intelligence Jawa Timur */}
      <div className="bg-white text-slate-900 rounded-xl p-6 border border-slate-200 shadow-card flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulseGlow" />
            <h1 className="text-xl font-black tracking-tight text-slate-900">
              Food Price Intelligence Jawa Timur
            </h1>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Business Intelligence Terminal · Pasar Tradisional PIHPS Bank Indonesia ({formatTanggal(tanggal_mulai)} s/d {formatTanggal(tanggal_akhir)})
          </p>
        </div>

        <div className="flex items-center gap-3 font-mono text-xs text-slate-700">
          <div className="bg-slate-50 border border-slate-200 px-3.5 py-1.5 rounded-lg">
            <span className="text-slate-500 mr-2">TOTAL DATA:</span>
            <span className="font-bold text-emerald-700">{formatAngkaPendek(total_observasi)} Baris Observasi</span>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricBox
          label="Komoditas Terdaftar"
          value={`${harga_stats.length} Item`}
          sub="Pangan Pokok Jawa Timur"
          badge="AKTIF"
          sparkValues={harga_stats.map(s => s.harga_rata)}
          sparkColor="#059669"
          icon={Package}
        />
        <MetricBox
          label="Cakupan Observasi"
          value={formatAngkaPendek(total_observasi)}
          sub="Data Aktual PIHPS (Jan 2021–Sep 2026)"
          badge="TERVERIFIKASI"
          sparkValues={(trends[KOMODITAS_LIST[2]] || []).slice(-12).map(d => d.harga)}
          sparkColor="#0284c7"
          icon={Activity}
        />
        <MetricBox
          label="Lonjakan Tertinggi"
          value={top_kenaikan[0]?.komoditas ?? '-'}
          sub="30 Hari Terakhir"
          badge="PERHATIAN"
          trend={top_kenaikan[0]?.perubahan_pct}
          sparkValues={(trends[top_kenaikan[0]?.komoditas] || []).slice(-12).map(d => d.harga)}
          sparkColor="#d97706"
          icon={TrendingUp}
        />
        <MetricBox
          label="Penurunan Terbesar"
          value={top_penurunan[0]?.komoditas ?? '-'}
          sub="30 Hari Terakhir"
          badge="TURUN"
          trend={top_penurunan[0]?.perubahan_pct}
          sparkValues={(trends[top_penurunan[0]?.komoditas] || []).slice(-12).map(d => d.harga)}
          sparkColor="#10b981"
          icon={TrendingDown}
        />
      </div>

      {/* Kotak Ringkasan Temuan Utama */}
      <div className="bg-emerald-50/70 border border-emerald-200 rounded-xl p-4 flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
        <div className="flex items-start gap-2.5 text-xs text-slate-700 leading-relaxed">
          <Sparkles className="w-4 h-4 text-emerald-700 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold text-emerald-900">Ringkasan Temuan Utama (Jan 2021 – Sep 2026)</p>
            <p className="mt-0.5 tabular-nums">
              Rata-rata nominal tertinggi adalah <strong>{highestPriceItem?.komoditas}</strong> ({formatRupiah(highestPriceItem?.harga_rata)}/kg) dan terendah <strong>{lowestPriceItem?.komoditas}</strong> ({formatRupiah(lowestPriceItem?.harga_rata)}/kg). Namun dari sisi gejolak persentase, <strong>{topVolatileItem?.komoditas}</strong> mencatat indeks volatilitas tertinggi (<strong>{topVolatileItem?.volatilitas}%</strong>).
            </p>
          </div>
        </div>
        {!isGuest && (
          <button
            type="button"
            onClick={handleExportSummary}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold shrink-0 shadow-sm"
          >
            <Download className="w-3.5 h-3.5" /> Unduh Ringkasan CSV
          </button>
        )}
      </div>

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b border-slate-200 pb-2">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={clsx(
              'flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all',
              activeTab === tab.id
                ? 'bg-slate-900 text-white shadow-sm'
                : 'text-slate-500 hover:text-slate-900 hover:bg-slate-100'
            )}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {/* TAB 1: GRAFIK TEMA TERANG YANG BERSIH DAN JELAS */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* Container Grafik Tema Terang */}
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm relative overflow-hidden">
            {/* Header Grafik */}
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 pb-4 border-b border-slate-100 mb-6">
              <div>
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500" />
                  <h3 className="text-base font-extrabold text-slate-900 tracking-wide">
                    Rata-Rata Harga Pangan Periode Penuh
                  </h3>
                </div>
                <p className="text-xs text-slate-600 font-mono mt-1 tabular-nums">
                  PERIODE: JAN 2021 – SEP 2026 · SATUAN: Rp/kg (Minyak Goreng: Rp/liter) · GARIS ACUAN: {formatRupiah(grandAvg)}
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-3 text-xs font-mono">
                <div className="inline-flex rounded-lg bg-slate-100 p-0.5 border border-slate-200">
                  <button
                    type="button"
                    onClick={() => setExcludeSapi(false)}
                    className={clsx(
                      'px-2.5 py-1 rounded-md text-[11px] font-bold transition-all',
                      !excludeSapi ? 'bg-emerald-600 text-white shadow-sm' : 'text-slate-600 hover:text-slate-900'
                    )}
                  >
                    Semua (10)
                  </button>
                  <button
                    type="button"
                    onClick={() => setExcludeSapi(true)}
                    className={clsx(
                      'px-2.5 py-1 rounded-md text-[11px] font-bold transition-all',
                      excludeSapi ? 'bg-emerald-600 text-white shadow-sm' : 'text-slate-600 hover:text-slate-900'
                    )}
                  >
                    Tanpa D. Sapi (9)
                  </button>
                </div>
                <div className="flex items-center gap-1.5 text-slate-500 tabular-nums">
                  <span className="w-4 h-0.5 bg-amber-500 border-t border-dashed border-amber-500" />
                  <span>Garis Acuan ({formatRupiah(grandAvg)})</span>
                </div>
              </div>
            </div>

            {/* Area Grafik Recharts */}
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 25, right: 15, bottom: 20, left: 10 }}>
                  <defs>
                    <linearGradient id="neonBar" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#10B981" stopOpacity={1} />
                      <stop offset="60%" stopColor="#059669" stopOpacity={0.9} />
                      <stop offset="100%" stopColor="#047857" stopOpacity={0.75} />
                    </linearGradient>
                    <linearGradient id="highBar" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#F59E0B" stopOpacity={1} />
                      <stop offset="100%" stopColor="#D97706" stopOpacity={0.8} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                  <XAxis
                    dataKey="shortName"
                    tick={{ fontSize: 11, fill: '#475569', fontWeight: 600 }}
                    stroke="#CBD5E1"
                    interval={0}
                    height={35}
                  />
                  <YAxis
                    tick={{ fontSize: 10, fill: '#64748B', fontFamily: 'JetBrains Mono' }}
                    stroke="#CBD5E1"
                    tickFormatter={v => `${(v / 1000).toFixed(0)}k`}
                    width={45}
                  />
                  <Tooltip content={<ChartTooltip grandAvg={grandAvg} />} />
                  <ReferenceLine
                    y={grandAvg}
                    stroke="#D97706"
                    strokeDasharray="4 4"
                    strokeWidth={1.5}
                  />
                  <Bar
                    dataKey="rata"
                    radius={[8, 8, 0, 0]}
                    maxBarSize={48}
                  >
                    {chartData.map((entry) => (
                      <Cell
                        key={entry.komoditas}
                        fill={entry.rata > 80000 ? 'url(#highBar)' : 'url(#neonBar)'}
                      />
                    ))}
                    <LabelList
                      dataKey="rata"
                      position="top"
                      formatter={v => `${(v / 1000).toFixed(0)}k`}
                      style={{ fontSize: 10, fill: '#1E293B', fontFamily: 'JetBrains Mono', fontWeight: 700 }}
                      offset={8}
                    />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Catatan Penjelasan Grafik */}
            <div className="mt-4 p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-600 flex items-start gap-2.5 leading-relaxed">
              <Info className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
              <span>
                Grafik ini menampilkan <strong>rata-rata harga nominal periode penuh (Jan 2021 – Sep 2026)</strong>, bukan lonjakan sesaat. <strong>Daging Sapi Kualitas I</strong> berada paling atas karena struktur biaya dan harga per kg-nya memang lebih tinggi dibanding komoditas lain (gunakan tombol <em>Tanpa D. Sapi (9)</em> di atas untuk melihat perbandingan 9 komoditas lainnya lebih jelas). Untuk gejolak kenaikan antar-komoditas, lihat tab <strong>Indeks Disparitas &amp; Volatilitas</strong>.
              </span>
            </div>
          </div>

          {/* Grid Informasi Spread & Analisis Ringkas */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3">
            {chartData.map(s => (
              <div key={s.komoditas} className="card p-3.5 border-slate-200 hover:border-emerald-400 transition-all">
                <p className="text-xs font-bold text-slate-800 truncate">{s.komoditas}</p>
                <p className="text-base font-black font-mono text-slate-900 mt-1">
                  {formatRupiah(s.rata)}
                </p>
                <div className="mt-2 pt-2 border-t border-slate-100 flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>Min: {formatRupiah(s.min)}</span>
                  <span>Max: {formatRupiah(s.max)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 2: MULTI LINE TREN */}
      {activeTab === 'trend' && (
        <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 mb-4 pb-3 border-b border-slate-100">
            <div>
              <h3 className="text-base font-extrabold text-slate-900">Dinamika Harga Multi-Komoditas (60 Hari Terakhir)</h3>
              <p className="text-xs text-slate-500 font-mono mt-0.5">KORELASI HARGA PASAR TRADISIONAL JAWA TIMUR</p>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={380}>
            <LineChart data={trendMultiData} margin={{ top: 10, right: 20, bottom: 0, left: 10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="tanggal" tick={{ fontSize: 10, fill: '#64748B', fontFamily: 'JetBrains Mono' }} stroke="#CBD5E1" />
              <YAxis tick={{ fontSize: 10, fill: '#64748B', fontFamily: 'JetBrains Mono' }} tickFormatter={v => `${(v / 1000).toFixed(0)}k`} stroke="#CBD5E1" />
              <Tooltip formatter={(v, name) => [formatRupiah(v), name]} contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#E2E8F0', borderRadius: 8, color: '#0F172A' }} />
              <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px', color: '#475569' }} />
              {KOMODITAS_LIST.slice(0, 6).map(k => (
                <Line
                  key={k}
                  type="monotone"
                  dataKey={k}
                  name={k}
                  stroke={KOMODITAS_COLORS[k]}
                  strokeWidth={2.5}
                  dot={false}
                  connectNulls
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* TAB 3: VOLATILITAS RADAR */}
      {activeTab === 'volatility' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card">
            <h3 className="section-title mb-1">Peta Radar Volatilitas Komoditas</h3>
            <p className="text-xs text-slate-400 mb-4 font-mono">SEBARAN PERSENTASE FLUKTUASI HARGA</p>
            <ResponsiveContainer width="100%" height={320}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#E2E8F0" />
                <PolarAngleAxis dataKey="komoditas" tick={{ fontSize: 10, fill: '#475569' }} />
                <PolarRadiusAxis angle={90} tick={{ fontSize: 9, fill: '#94A3B8' }} />
                <Radar
                  name="Volatilitas (%)"
                  dataKey="volatilitas"
                  stroke="#059669"
                  fill="#10B981"
                  fillOpacity={0.25}
                  strokeWidth={2}
                />
                <Tooltip formatter={(v) => [`${v}%`, 'Tingkat Volatilitas']} />
              </RadarChart>
            </ResponsiveContainer>
          </div>

          <div className="card space-y-3">
            <h3 className="section-title">Matriks Peringkat Risiko Volatilitas</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-100 text-slate-400 font-mono text-[11px]">
                    <th className="py-2.5">KOMODITAS</th>
                    <th className="py-2.5 text-right">SPREAD HARGA</th>
                    <th className="py-2.5 text-right">TINGKAT RESIKO</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-50 font-mono">
                  {harga_stats
                    .map(s => ({
                      ...s,
                      vol: s.harga_rata > 0 ? ((s.harga_max - s.harga_min) / s.harga_rata) * 100 : 0
                    }))
                    .sort((a, b) => b.vol - a.vol)
                    .map(item => (
                      <tr key={item.komoditas}>
                        <td className="py-2.5 font-sans font-bold text-slate-800">{item.komoditas}</td>
                        <td className="py-2.5 text-right text-slate-500">{formatRupiah(item.harga_max - item.harga_min)}</td>
                        <td className="py-2.5 text-right font-bold">
                          <span className={clsx(
                            'px-2 py-0.5 rounded text-[10px]',
                            item.vol > 35 ? 'bg-rose-50 text-rose-700 border border-rose-200' :
                            item.vol > 20 ? 'bg-amber-50 text-amber-700 border border-amber-200' :
                            'bg-emerald-50 text-emerald-700 border border-emerald-200'
                          )}>
                            {item.vol.toFixed(1)}% {item.vol > 35 ? 'TINGGI' : item.vol > 20 ? 'SEDANG' : 'RENDAH'}
                          </span>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
