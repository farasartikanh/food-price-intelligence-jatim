import { useState, useEffect } from 'react'
import { useAuth } from '../auth/AuthContext'
import { historicalApi } from '../api/historicalApi'
import { metadataApi } from '../api/dashboardApi'
import { KOMODITAS_LIST, KOMODITAS_COLORS, PROVINSI_UTAMA, getSatuan } from '../constants'
import { formatRupiah, formatPersen } from '../utils/formatRupiah'
import { formatTanggal, formatTanggalPendek } from '../utils/formatDate'
import LoadingSpinner from '../components/common/LoadingSpinner'
import {
  TrendingUp, Download, Calendar, Filter, ArrowUpRight,
  ArrowDownRight, Calculator, Database, RefreshCw
} from 'lucide-react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, BarChart, Bar, ReferenceLine
} from 'recharts'
import clsx from 'clsx'

export default function HistoricalPage() {
  const { isGuest } = useAuth()
  const [komoditas, setKomoditas] = useState(KOMODITAS_LIST[0])
  const [wilayah, setWilayah] = useState(PROVINSI_UTAMA)
  const [provinces, setProvinces] = useState([PROVINSI_UTAMA])
  const [rentangHari, setRentangHari] = useState(30)
  const [customRange, setCustomRange] = useState({ mulai: '', akhir: '' })
  const [useCustomRange, setUseCustomRange] = useState(false)
  
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [exporting, setExporting] = useState(false)
  const [showAllLogs, setShowAllLogs] = useState(false)
  const [logFilter, setLogFilter] = useState('semua') // 'semua' | 'naik' | 'turun' | 'tetap'
  const [logDateSearch, setLogDateSearch] = useState('')

  // Ambil daftar provinsi yang ada
  useEffect(() => {
    metadataApi.getProvinces()
      .then(res => {
        if (res.data?.data?.length > 0) {
          setProvinces(res.data.data)
        }
      })
      .catch(() => {})
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const params = {
        komoditas,
        wilayah,
        ...(useCustomRange && customRange.mulai && customRange.akhir
          ? { tanggal_mulai: customRange.mulai, tanggal_akhir: customRange.akhir }
          : { rentang_hari: rentangHari })
      }
      const res = await historicalApi.getHistoricalData(params)
      setData(res.data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [komoditas, wilayah, rentangHari, useCustomRange])

  const handleExport = async () => {
    setExporting(true)
    try {
      const params = {
        komoditas,
        wilayah,
                ...(records.length > 0
          ? { tanggal_mulai: records[0].tanggal, tanggal_akhir: records[records.length - 1].tanggal }
          : {})
      }
      const filename = `historis_${komoditas.toLowerCase().replace(/ /g, '_')}_${wilayah.toLowerCase().replace(/ /g, '_')}.csv`
      await historicalApi.downloadCsv(params, filename)
    } catch (e) {
      console.error(e)
    } finally {
      setExporting(false)
    }
  }

  const stats = data?.statistik || {}
  const records = data?.data || []
  const satuan = getSatuan(komoditas)
  const primaryColor = KOMODITAS_COLORS[komoditas] || '#16a34a'

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Header & Filter Bar */}
      <div className="card">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 pb-4 border-b border-gray-100">
          <div>
            <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-primary-600" />
              Analisis Historis Harga
            </h1>
            <p className="text-xs text-gray-500 mt-1">
              {isGuest
                ? 'Telusuri riwayat pergerakan harga dan statistik volatilitas komoditas pangan'
                : 'Telusuri riwayat pergerakan harga, statistik volatilitas, dan ekspor data ke CSV'}
            </p>
          </div>
          {!isGuest && (
            <button
              onClick={handleExport}
              disabled={exporting || records.length === 0}
              className="btn-primary text-sm shadow-sm"
            >
              <Download className="w-4 h-4" />
              {exporting ? 'Mengunduh...' : 'Unduh CSV'}
            </button>
          )}
        </div>

        {/* Filter Controls */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 pt-4">
          <div>
            <label className="label-text">Komoditas</label>
            <select
              value={komoditas}
              onChange={(e) => setKomoditas(e.target.value)}
              className="input-field mt-1"
            >
              {KOMODITAS_LIST.map((k) => (
                <option key={k} value={k}>{k}</option>
              ))}
            </select>
          </div>

          <div className="sm:col-span-2">
            <label className="label-text">Rentang Waktu</label>
            <div className="flex flex-wrap items-center gap-1.5 mt-1">
              {[
                { label: '7 Hari', val: 7 },
                { label: '30 Hari', val: 30 },
                { label: '90 Hari', val: 90 },
                { label: '180 Hari', val: 180 },
                { label: '365 Hari', val: 365 },
              ].map((btn) => (
                <button
                  key={btn.val}
                  type="button"
                  onClick={() => {
                    setUseCustomRange(false)
                    setRentangHari(btn.val)
                  }}
                  className={clsx(
                    'px-3 py-1.5 rounded-lg text-xs font-medium transition-colors',
                    !useCustomRange && rentangHari === btn.val
                      ? 'bg-emerald-600 text-white shadow-sm'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  )}
                >
                  {btn.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner text="Memuat data historis..." />
      ) : records.length === 0 ? (
        <div className="card text-center py-16 text-gray-400">
          <Database className="w-10 h-10 mx-auto text-gray-300 mb-2" />
          <p className="font-semibold text-gray-600">Tidak ada data untuk kombinasi filter ini</p>
          <p className="text-xs text-gray-400 mt-1">Silakan coba pilih komoditas atau wilayah lain</p>
        </div>
      ) : (
        <>
          {/* Ringkasan Statistik Deskriptif */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
            <div className="card text-center p-3">
              <p className="text-xs text-gray-500">Rata-rata</p>
              <p className="text-base font-bold text-gray-900 mt-0.5">{formatRupiah(stats.rata_rata)}</p>
            </div>
            <div className="card text-center p-3">
              <p className="text-xs text-gray-500">Harga Terendah</p>
              <p className="text-base font-bold text-primary-600 mt-0.5">{formatRupiah(stats.min)}</p>
            </div>
            <div className="card text-center p-3">
              <p className="text-xs text-gray-500">Harga Tertinggi</p>
              <p className="text-base font-bold text-danger-600 mt-0.5">{formatRupiah(stats.max)}</p>
            </div>
            <div className="card text-center p-3">
              <p className="text-xs text-gray-500">Standar Deviasi</p>
              <p className="text-base font-bold text-amber-600 mt-0.5">± {formatRupiah(stats.std_dev)}</p>
            </div>
            <div className="card text-center p-3">
              <p className="text-xs text-gray-500">Total Observasi</p>
              <p className="text-base font-bold text-blue-600 mt-0.5">{stats.jumlah} Hari</p>
            </div>
          </div>

          {/* Grafik Garis Area Tren Harga */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="section-title">Grafik Pergerakan Harga Historis</h3>
                <p className="text-xs text-gray-400 mt-0.5">{komoditas} di {wilayah} ({records.length} titik data)</p>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={records} margin={{ top: 10, right: 10, bottom: 0, left: 10 }}>
                <defs>
                  <linearGradient id="colorHist" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={primaryColor} stopOpacity={0.25} />
                    <stop offset="95%" stopColor={primaryColor} stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis
                  dataKey="tanggal"
                  tick={{ fontSize: 10, fill: '#9ca3af' }}
                  tickFormatter={(val) => val.slice(5)}
                />
                <YAxis
                  tick={{ fontSize: 10, fill: '#9ca3af' }}
                  tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`}
                />
                <Tooltip
                  formatter={(v) => [formatRupiah(v, satuan), 'Harga']}
                  labelFormatter={(l) => formatTanggal(l, true)}
                />
                <Area
                  type="monotone"
                  dataKey="harga"
                  stroke={primaryColor}
                  strokeWidth={2.5}
                  fill="url(#colorHist)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Grafik Fluktuasi Harian */}
          <div className="card">
            <h3 className="section-title mb-1">Perubahan Harga Harian (%)</h3>
            <p className="text-xs text-gray-400 mb-4">Persentase kenaikan (merah) atau penurunan (hijau) dibandingkan hari sebelumnya</p>
            <ResponsiveContainer width="100%" height={180}>
              <BarChart data={records} margin={{ top: 10, right: 10, bottom: 0, left: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="tanggal" tick={{ fontSize: 9, fill: '#9ca3af' }} tickFormatter={(val) => val.slice(5)} />
                <YAxis tick={{ fontSize: 9, fill: '#9ca3af' }} tickFormatter={(v) => `${v}%`} />
                <Tooltip
                  formatter={(v) => [formatPersen(v), 'Perubahan']}
                  labelFormatter={(l) => formatTanggal(l, true)}
                />
                <ReferenceLine y={0} stroke="#cbd5e1" />
                <Bar
                  dataKey="perubahan_harian_pct"
                  name="Perubahan"
                  shape={(props) => {
                    const { x, y, width, height, value } = props
                    const fill = value > 0 ? '#ef4444' : '#16a34a'
                    return <rect x={x} y={height < 0 ? y + height : y} width={width} height={Math.abs(height)} fill={fill} rx={2} />
                  }}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Tabel Catatan Data */}
          <div className="card">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-3">
              <h3 className="section-title">Tabel Log Pencatatan Harga</h3>
              <div className="flex flex-wrap items-center gap-2">
                <input
                  type="text"
                  placeholder="Cari tanggal (YYYY-MM)..."
                  value={logDateSearch}
                  onChange={(e) => setLogDateSearch(e.target.value)}
                  className="input-field text-xs py-1.5 px-2.5 w-40"
                />
                <select
                  value={logFilter}
                  onChange={(e) => setLogFilter(e.target.value)}
                  className="input-field text-xs py-1.5 px-2.5 w-auto"
                >
                  <option value="semua">Semua Perubahan</option>
                  <option value="naik">Naik (+%)</option>
                  <option value="turun">Turun (-%)</option>
                  <option value="tetap">Tetap (0%)</option>
                </select>
                <button
                  type="button"
                  onClick={() => setShowAllLogs(!showAllLogs)}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 text-white hover:bg-emerald-700 transition-colors"
                >
                  {showAllLogs ? 'Ringkas (15 Terakhir)' : `Lihat Semua (${records.length} Tanggal)`}
                </button>
              </div>
            </div>
            <div className="overflow-x-auto max-h-96 overflow-y-auto">
              <table className="w-full text-left text-xs">
                <thead className="sticky top-0 bg-gray-50">
                  <tr className="border-b border-gray-100 text-gray-500 font-semibold">
                    <th className="py-2.5 px-3">Tanggal</th>
                    <th className="py-2.5 px-3">Harga</th>
                    <th className="py-2.5 px-3">Perubahan Harian (%)</th>
                    <th className="py-2.5 px-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {(() => {
                    const filtered = [...records].reverse().filter((row) => {
                      if (logDateSearch && !row.tanggal.includes(logDateSearch)) return false
                      if (logFilter === 'naik') return row.perubahan_harian_pct > 0
                      if (logFilter === 'turun') return row.perubahan_harian_pct < 0
                      if (logFilter === 'tetap') return row.perubahan_harian_pct === 0
                      return true
                    })
                    const visible = showAllLogs ? filtered : filtered.slice(0, 15)
                    return visible.map((row) => (
                      <tr key={row.tanggal} className="hover:bg-gray-50/50">
                        <td className="py-2 px-3 font-medium text-gray-800">{formatTanggal(row.tanggal)}</td>
                        <td className="py-2 px-3 font-semibold text-gray-900">{formatRupiah(row.harga, satuan)}</td>
                        <td className="py-2 px-3">
                          <span
                            className={clsx(
                              'font-medium inline-flex items-center gap-0.5',
                              row.perubahan_harian_pct > 0
                                ? 'text-red-600'
                                : row.perubahan_harian_pct < 0
                                ? 'text-emerald-600'
                                : 'text-gray-400'
                            )}
                          >
                            {formatPersen(row.perubahan_harian_pct)}
                          </span>
                        </td>
                        <td className="py-2 px-3">
                          <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-medium">
                            Aktual PIHPS
                          </span>
                        </td>
                      </tr>
                    ))
                  })()}
                </tbody>
              </table>
            </div>
            <p className="text-[11px] text-gray-400 mt-2 text-right">
              {showAllLogs ? `Menampilkan seluruh ${records.length} tanggal sesuai filter` : 'Menampilkan 15 observasi terakhir (klik "Lihat Semua" untuk melihat seluruh tanggal)'}
            </p>
          </div>
        </>
      )}
    </div>
  )
}
