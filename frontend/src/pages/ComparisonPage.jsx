import { useState, useEffect } from 'react'
import { comparisonApi } from '../api/comparisonApi'
import { KOMODITAS_LIST, KOMODITAS_COLORS, PROVINSI_UTAMA, getSatuan } from '../constants'
import { formatRupiah } from '../utils/formatRupiah'
import { formatTanggal } from '../utils/formatDate'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { GitCompare, Package, CalendarDays } from 'lucide-react'
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import clsx from 'clsx'

const HORIZON_OPTIONS = [
  { label: '3 Hari', val: 3 },
  { label: '7 Hari', val: 7 },
  { label: '14 Hari', val: 14 },
  { label: '30 Hari', val: 30 },
  { label: '90 Hari', val: 90 },
  { label: '365 Hari', val: 365 },
]

export default function ComparisonPage() {
  const [activeTab, setActiveTab] = useState('commodities') // 'commodities' | 'yearly'
  const [rentangHari, setRentangHari] = useState(30)
  const [loading, setLoading] = useState(false)

  // Tab 1: Antarkomoditas (10 komoditas dapat diklik)
  const [selectedKomoditasList, setSelectedKomoditasList] = useState([
    KOMODITAS_LIST[0], KOMODITAS_LIST[2], KOMODITAS_LIST[4],
  ])
  const [komoditasData, setKomoditasData] = useState(null)

  // Tab 2: Harga Rata-rata Tahunan (Jawa Timur)
  const [yearlyKomoditas, setYearlyKomoditas] = useState(KOMODITAS_LIST[2])
  const [yearlyData, setYearlyData] = useState(null)

  const toggleKomoditas = (kom) => {
    setSelectedKomoditasList((prev) => {
      if (prev.includes(kom)) {
        return prev.length > 1 ? prev.filter((item) => item !== kom) : prev
      }
      return [...prev, kom]
    })
  }

  const fetchCommodities = async () => {
    setLoading(true)
    try {
      const res = await comparisonApi.compareCommodities({
        wilayah: PROVINSI_UTAMA,
        komoditas_list: selectedKomoditasList,
        rentang_hari: rentangHari,
      })
      setKomoditasData(res.data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  const fetchYearly = async () => {
    setLoading(true)
    try {
      const res = await comparisonApi.compareYearly({
        komoditas: yearlyKomoditas,
        wilayah: PROVINSI_UTAMA,
      })
      setYearlyData(res.data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (activeTab === 'commodities') fetchCommodities()
    else if (activeTab === 'yearly') fetchYearly()
  }, [activeTab, selectedKomoditasList, yearlyKomoditas, rentangHari])

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Header & Selector Horizon */}
      <div className="card">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4 pb-4 border-b border-gray-100">
          <div>
            <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
              <GitCompare className="w-5 h-5 text-emerald-600" />
              Disparitas &amp; Komparasi Harga — {PROVINSI_UTAMA}
            </h1>
            <p className="text-xs text-gray-500 mt-1">
              Bandingkan pergerakan harga antarkomoditas serta harga rata-rata tahunan di Provinsi {PROVINSI_UTAMA}
            </p>
          </div>

          {/* Selector Horizon: 3, 7, 14, 30, 90, 365 Hari (khusus Antarkomoditas) */}
          {activeTab === 'commodities' && (
            <div className="flex flex-wrap items-center gap-1.5 bg-gray-100 p-1 rounded-xl">
              {HORIZON_OPTIONS.map((r) => (
                <button
                  key={r.val}
                  type="button"
                  onClick={() => setRentangHari(r.val)}
                  className={clsx(
                    'px-3 py-1.5 text-xs font-semibold rounded-lg transition-all',
                    rentangHari === r.val
                      ? 'bg-emerald-600 text-white shadow-sm'
                      : 'text-gray-700 hover:bg-gray-200'
                  )}
                >
                  {r.label}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Tab Selector */}
        <div className="flex gap-2 pt-4">
          {[
            { id: 'commodities', label: 'Antarkomoditas', icon: Package },
            { id: 'yearly', label: 'Harga Rata-rata Tahunan', icon: CalendarDays },
          ].map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={clsx(
                  'flex items-center gap-2 px-4 py-2 text-xs font-semibold rounded-xl transition-all border',
                  activeTab === tab.id
                    ? 'bg-emerald-600 border-emerald-600 text-white shadow-sm'
                    : 'bg-white border-gray-200 text-gray-700 hover:bg-gray-50'
                )}
              >
                <Icon className="w-4 h-4" />
                {tab.label}
              </button>
            )
          })}
        </div>
      </div>

      {/* ── TAB 1: ANTARKOMODITAS ── */}
      {activeTab === 'commodities' && (
        <div className="space-y-4">
          <div className="card">
            <div className="flex flex-col gap-2">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <label className="label-text">
                  Pilih Komoditas di {PROVINSI_UTAMA} (klik untuk aktif/nonaktif):
                </label>
                <span className="text-[11px] text-gray-500">
                  Terpilih: <strong>{selectedKomoditasList.length}</strong> / {KOMODITAS_LIST.length} komoditas
                </span>
              </div>
              <div className="flex flex-wrap gap-2 pt-1">
                {KOMODITAS_LIST.map((kom) => {
                  const active = selectedKomoditasList.includes(kom)
                  return (
                    <button
                      key={kom}
                      type="button"
                      onClick={() => toggleKomoditas(kom)}
                      className={clsx(
                        'px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all flex items-center gap-1.5',
                        active
                          ? 'bg-emerald-600 border-emerald-600 text-white shadow-sm'
                          : 'bg-gray-50 border-gray-200 text-gray-700 hover:bg-gray-100'
                      )}
                    >
                      <span
                        className="w-2 h-2 rounded-full shrink-0"
                        style={{ backgroundColor: active ? '#ffffff' : (KOMODITAS_COLORS[kom] || '#6b7280') }}
                      />
                      {kom}
                    </button>
                  )
                })}
              </div>
            </div>
          </div>

          {loading ? (
            <LoadingSpinner text="Membandingkan data antarkomoditas..." />
          ) : (
            <div className="card">
              <h3 className="section-title mb-1">
                Dinamika Harga Antarkomoditas — {PROVINSI_UTAMA}
              </h3>
              <p className="text-xs text-gray-400 mb-4">
                Grafik perbandingan {selectedKomoditasList.length} komoditas dalam {rentangHari} hari terakhir
              </p>
              <ResponsiveContainer width="100%" height={360}>
                <LineChart data={komoditasData?.data || []} margin={{ top: 10, right: 20, bottom: 0, left: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="tanggal" tick={{ fontSize: 10, fill: '#9ca3af' }} tickFormatter={(v) => v.slice(5)} />
                  <YAxis tick={{ fontSize: 10, fill: '#9ca3af' }} tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`} />
                  <Tooltip
                    formatter={(v, name) => [formatRupiah(v), name]}
                    labelFormatter={(l) => formatTanggal(l, true)}
                  />
                  <Legend />
                  {(komoditasData?.commodities || []).map((kom) => (
                    <Line
                      key={kom}
                      type="monotone"
                      dataKey={kom}
                      name={kom}
                      stroke={KOMODITAS_COLORS[kom] || '#6b7280'}
                      strokeWidth={2}
                      dot={false}
                    />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}

      {/* ── TAB 2: HARGA RATA-RATA TAHUNAN ── */}
      {activeTab === 'yearly' && (
        <div className="space-y-4">
          <div className="card">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <label className="label-text">Pilih Komoditas ({PROVINSI_UTAMA})</label>
                <select
                  value={yearlyKomoditas}
                  onChange={(e) => setYearlyKomoditas(e.target.value)}
                  className="input-field mt-1 w-72"
                >
                  {KOMODITAS_LIST.map((k) => (
                    <option key={k} value={k}>{k}</option>
                  ))}
                </select>
              </div>
              <p className="text-xs text-gray-500">
                Agregasi rata-rata, minimum, dan maksimum tahunan (2021–2026) · Satuan: <strong>Rp/{getSatuan(yearlyKomoditas)}</strong>
              </p>
            </div>
          </div>

          {loading ? (
            <LoadingSpinner text="Menghitung harga rata-rata tahunan..." />
          ) : (
            <>
              <div className="card">
                <h3 className="section-title mb-1">
                  Harga Rata-rata Tahunan {PROVINSI_UTAMA} — {yearlyKomoditas}
                </h3>
                <p className="text-xs text-gray-400 mb-4">
                  Perbandingan rata-rata tahunan, harga terendah (Min), dan harga tertinggi (Max) per tahun
                </p>
                <ResponsiveContainer width="100%" height={320}>
                  <BarChart data={yearlyData?.data || []} margin={{ top: 10, right: 20, bottom: 0, left: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                    <XAxis dataKey="tahun" tick={{ fontSize: 11, fill: '#6b7280' }} />
                    <YAxis tick={{ fontSize: 10, fill: '#9ca3af' }} tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`} />
                    <Tooltip formatter={(v, name) => [formatRupiah(v), name]} />
                    <Legend />
                    <Bar dataKey="min" name="Minimum" fill="#94a3b8" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="rata_rata" name="Rata-rata Tahunan" fill="#059669" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="max" name="Maksimum" fill="#f97316" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="card overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-gray-50 text-gray-600 uppercase text-[10px]">
                    <tr>
                      <th className="px-4 py-2.5">Tahun</th>
                      <th className="px-3 py-2.5 text-right">Rata-rata Tahunan</th>
                      <th className="px-3 py-2.5 text-right">Minimum</th>
                      <th className="px-3 py-2.5 text-right">Maksimum</th>
                      <th className="px-3 py-2.5 text-right">Jumlah Hari Tercatat</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {(yearlyData?.data || []).map((row) => (
                      <tr key={row.tahun} className="hover:bg-gray-50">
                        <td className="px-4 py-2.5 font-bold text-gray-900">{row.tahun}</td>
                        <td className="px-3 py-2.5 text-right font-bold text-emerald-700">{formatRupiah(row.rata_rata)}</td>
                        <td className="px-3 py-2.5 text-right text-gray-600">{formatRupiah(row.min)}</td>
                        <td className="px-3 py-2.5 text-right text-orange-600 font-semibold">{formatRupiah(row.max)}</td>
                        <td className="px-3 py-2.5 text-right text-gray-500">{row.jumlah_hari} hari</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  )
}
