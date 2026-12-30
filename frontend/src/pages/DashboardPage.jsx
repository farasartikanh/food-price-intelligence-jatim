import { useEffect, useState } from 'react'
import { dashboardApi } from '../api/dashboardApi'
import { useAuth } from '../auth/AuthContext'
import { KOMODITAS_COLORS, PROVINSI_UTAMA, EW_STATUS, getSatuan } from '../constants'
import { formatRupiah, formatPersen } from '../utils/formatRupiah'
import { formatTanggal } from '../utils/formatDate'
import LoadingSpinner from '../components/common/LoadingSpinner'
import CommodityMonitoringTable from '../components/bi/CommodityMonitoringTable'
import {
  TrendingUp, TrendingDown, Minus, AlertTriangle,
  RefreshCw, MapPin, Calendar, LayoutGrid, List,
  Activity, ShieldCheck, Flame, ArrowUpRight
} from 'lucide-react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, AreaChart, Area
} from 'recharts'
import clsx from 'clsx'

function KpiCard({ title, value, subtitle, icon: Icon, trend, color = 'emerald' }) {
  return (
    <div className="card relative overflow-hidden group">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-[11px] font-bold text-slate-400 uppercase tracking-wider font-mono">{title}</p>
          <p className="text-2xl font-black text-slate-900 mt-1 font-mono tracking-tight">{value}</p>
          {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
        </div>
        <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 text-slate-700 group-hover:scale-105 transition-transform">
          <Icon className="w-5 h-5 text-slate-600" />
        </div>
      </div>
      {trend && (
        <div className="mt-3 pt-2.5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-x-3 gap-y-0.5 text-xs">
          <span className="text-slate-400 text-[11px] font-mono whitespace-nowrap">STATUS PASAR</span>
          <span className="font-bold text-amber-600 flex items-center gap-0.5">
            {trend}
          </span>
        </div>
      )}
    </div>
  )
}

export default function DashboardPage() {
  const { user } = useAuth()
  const [summary, setSummary] = useState(null)
  const [warnings, setWarnings] = useState(null)
  const [trend, setTrend] = useState(null)
  const [selectedKomoditas, setSelectedKomoditas] = useState('Beras Kualitas Medium I')
  const [trendDays, setTrendDays] = useState(30)
  const [loading, setLoading] = useState(true)
  const [lastUpdate, setLastUpdate] = useState(null)
  const [viewMode, setViewMode] = useState('table')

  const fetchData = async () => {
    setLoading(true)
    try {
      const [sumRes, warnRes] = await Promise.all([
        dashboardApi.getSummary(PROVINSI_UTAMA),
        dashboardApi.getEarlyWarnings(PROVINSI_UTAMA),
      ])
      setSummary(sumRes.data)
      setWarnings(warnRes.data)
      setLastUpdate(new Date().toLocaleTimeString('id-ID'))
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  useEffect(() => {
    dashboardApi.getPriceTrend(PROVINSI_UTAMA, selectedKomoditas, trendDays)
      .then(r => setTrend(r.data))
      .catch(() => {})
  }, [selectedKomoditas, trendDays])

  const activeWarnings = warnings?.data ?? []
  const items = summary?.data ?? []

  const countTekanan = items.filter(i => i.early_warning?.status === 'tekanan' || i.early_warning?.status === 'waspada').length
  const topMover = [...items].sort((a, b) => Math.abs(b.perubahan_7hari_pct || 0) - Math.abs(a.perubahan_7hari_pct || 0))[0]

  if (loading) return <LoadingSpinner text="Memuat intelijen harga pasar Jawa Timur..." />

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Title Bar */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 pb-1">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-extrabold text-slate-900 tracking-tight">
              Dashboard Intelijen Harga Pangan
            </h1>
            <span className="px-2.5 py-0.5 rounded bg-emerald-50 text-emerald-700 text-[10px] font-bold border border-emerald-200 uppercase font-mono">
              PROVINSI JAWA TIMUR
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1 flex items-center gap-2">
            <span>Pemantauan Pasar Tradisional Berbasis PIHPS Bank Indonesia</span>
            <span>•</span>
            <span className="font-mono text-slate-400">Pembaruan: {lastUpdate || 'Live'}</span>
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <div className="flex bg-slate-200/70 p-1 rounded-xl border border-slate-200">
            <button
              onClick={() => setViewMode('table')}
              className={clsx(
                'flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all',
                viewMode === 'table' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'
              )}
            >
              <List className="w-3.5 h-3.5" />
              Tabel Intelijen
            </button>
            <button
              onClick={() => setViewMode('grid')}
              className={clsx(
                'flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all',
                viewMode === 'grid' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'
              )}
            >
              <LayoutGrid className="w-3.5 h-3.5" />
              Grid Kartu
            </button>
          </div>

          <button onClick={fetchData} className="btn-secondary">
            <RefreshCw className="w-3.5 h-3.5" />
            Sinkronisasi
          </button>
        </div>
      </div>

      {/* KPI Cards Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          title="Komoditas Strategis"
          value="10 / 10"
          subtitle="Pangan Pokok Jawa Timur"
          icon={Activity}
          trend="Cakupan Lengkap"
        />
        <KpiCard
          title="Anomali / Tekanan"
          value={countTekanan.toString()}
          subtitle="Komoditas di atas ambang batas"
          icon={Flame}
          trend={countTekanan > 0 ? 'Perlu Intervensi' : 'Pasar Stabil'}
        />
        <KpiCard
          title="Pergerakan Terbesar"
          value={topMover ? topMover.komoditas : '-'}
          subtitle={topMover ? `${formatPersen(topMover.perubahan_7hari_pct)} (7 Hari)` : '-'}
          icon={TrendingUp}
          trend="Volatilitas Tertinggi"
        />
        <KpiCard
            title="Integritas Basis Data"
            value="Data Aktual"
            subtitle="Terintegrasi dengan PIHPS Bank Indonesia"
            icon={ShieldCheck}
            trend="Data Historis Tersedia"
        />
      </div>

      {/* Tampilan Tabel Intelijen Seperti Gambar Referensi */}
      {viewMode === 'table' ? (
        <CommodityMonitoringTable items={items} />
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
          {items.map(item => (
            <div key={item.komoditas} className="card-hover relative overflow-hidden">
              <div className="flex items-start justify-between">
                <div>
                  <p className="font-extrabold text-slate-900 text-sm">{item.komoditas}</p>
                  <p className="text-[10px] text-slate-400 font-mono">{item.kategori}</p>
                </div>
                <span className="text-xs font-mono font-bold text-amber-600">
                  {formatPersen(item.perubahan_7hari_pct)}
                </span>
              </div>
              <p className="text-lg font-black text-slate-900 mt-2 font-mono">
                {formatRupiah(item.harga_terbaru)}
              </p>
            </div>
          ))}
        </div>
      )}

      {/* Grafik Tren Detail 30 Hari Jawa Timur */}
      <div className="card">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 mb-4 pb-3 border-b border-slate-100">
          <div>
            <h2 className="section-title">Kurva Dinamika Historis {trendDays} Hari (Jawa Timur)</h2>
            <p className="text-xs text-slate-400 mt-0.5">Analisis tren mikro harga pasar tradisional Jawa Timur</p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <div className="inline-flex rounded-lg bg-slate-100 p-0.5 border border-slate-200">
              {[7, 30].map(d => (
                <button
                  key={d}
                  type="button"
                  onClick={() => setTrendDays(d)}
                  className={`px-2.5 py-1 rounded-md text-xs font-bold transition-all ${
                    trendDays === d
                      ? 'bg-emerald-600 text-white shadow-sm'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {d} Hari
                </button>
              ))}
            </div>
            <span className="text-xs text-slate-400 font-mono">KOMODITAS:</span>
            <select
              value={selectedKomoditas}
              onChange={e => setSelectedKomoditas(e.target.value)}
              className="input-field w-auto text-xs py-1.5 px-3 font-bold"
            >
              {items.map(i => (
                <option key={i.komoditas} value={i.komoditas}>{i.komoditas}</option>
              ))}
            </select>
          </div>
        </div>

        {trend?.data?.length > 0 ? (
          <ResponsiveContainer width="100%" height={260}>
            <AreaChart data={trend.data} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
              <defs>
                <linearGradient id="corpGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#059669" stopOpacity={0.2} />
                  <stop offset="95%" stopColor="#059669" stopOpacity={0.0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
              <XAxis
                dataKey="tanggal"
                tick={{ fontSize: 10, fill: '#64748B', fontFamily: 'JetBrains Mono' }}
                tickFormatter={v => v.slice(5)}
              />
              <YAxis
                tick={{ fontSize: 10, fill: '#64748B', fontFamily: 'JetBrains Mono' }}
                tickFormatter={v => `${(v / 1000).toFixed(0)}k`}
                width={46}
              />
              <Tooltip
                formatter={(v) => [formatRupiah(v, getSatuan(selectedKomoditas)), 'Harga']}
                labelFormatter={(l) => formatTanggal(l, true)}
                contentStyle={{
                  fontSize: 12,
                  borderRadius: 10,
                  border: '1px solid #E2E8F0',
                  boxShadow: '0 10px 25px -5px rgba(15, 23, 42, 0.1)',
                  fontFamily: 'Plus Jakarta Sans'
                }}
              />
              <Area
                type="monotone"
                dataKey="harga"
                stroke="#059669"
                strokeWidth={2.5}
                fill="url(#corpGradient)"
                dot={false}
                activeDot={{ r: 5, strokeWidth: 2, stroke: '#fff' }}
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-56 flex items-center justify-center text-slate-400 text-xs">
            Belum ada data tren untuk komoditas ini
          </div>
        )}
      </div>
    </div>
  )
}
