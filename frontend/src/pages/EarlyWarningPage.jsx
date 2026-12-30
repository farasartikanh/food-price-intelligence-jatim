import { useState, useEffect } from 'react'
import { dashboardApi } from '../api/dashboardApi'
import { KOMODITAS_LIST, KOMODITAS_COLORS, PROVINSI_UTAMA, EW_STATUS, getSatuan } from '../constants'
import { formatRupiah, formatPersen } from '../utils/formatRupiah'
import { formatTanggal } from '../utils/formatDate'
import LoadingSpinner from '../components/common/LoadingSpinner'
import {
  AlertTriangle, CheckCircle, Bell, ShieldAlert,
  HelpCircle, ArrowUpRight, ArrowDownRight, RefreshCw
} from 'lucide-react'
import clsx from 'clsx'

export default function EarlyWarningPage() {
  const [summary, setSummary] = useState([])
  const [filterStatus, setFilterStatus] = useState('all') // 'all' | 'waspada' | 'tinggi' | 'normal'
  const [loading, setLoading] = useState(true)
  const [ambang, setAmbang] = useState({ waspada: 5, tinggi: 10, window: 30 })

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await dashboardApi.getSummary(PROVINSI_UTAMA)
      setSummary(res.data?.data || [])
      if (res.data?.ambang) setAmbang(res.data.ambang)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  // Backend menamai kategori Tinggi 'tekanan'; kartu Normal mencakup juga penurunan harga
  const getKategori = (status) =>
    status === 'tekanan' ? 'tinggi' : status === 'waspada' ? 'waspada' : 'normal'

  const filteredItems = summary.filter(item => {
    if (filterStatus === 'all') return true
    return getKategori(item.early_warning?.status) === filterStatus
  })

  const countTinggi = summary.filter(i => getKategori(i.early_warning?.status) === 'tinggi').length
  const countWaspada = summary.filter(i => getKategori(i.early_warning?.status) === 'waspada').length
  const countNormal = summary.filter(i => getKategori(i.early_warning?.status) === 'normal').length

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Header */}
      <div className="card">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 pb-4 border-b border-gray-100">
          <div>
            <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-500" />
              Sistem Peringatan Dini (Early Warning System)
            </h1>
            <p className="text-xs text-gray-500 mt-1">
              Deteksi anomali lonjakan atau penurunan drastis harga pangan strategis di Provinsi Jawa Timur
            </p>
          </div>
          <button onClick={fetchData} className="btn-secondary text-xs">
            <RefreshCw className="w-3.5 h-3.5" />
            Muat Ulang
          </button>
        </div>

        {/* Counter Pills */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-4">
          <div
            onClick={() => setFilterStatus(filterStatus === 'tinggi' ? 'all' : 'tinggi')}
            className={clsx(
              'p-3 rounded-xl border cursor-pointer transition-all',
              filterStatus === 'tinggi' ? 'border-red-500 bg-red-50' : 'border-red-100 bg-red-50/50 hover:bg-red-50'
            )}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-red-700 flex items-center gap-1">
                <ShieldAlert className="w-4 h-4" /> Status Tinggi
              </span>
              <span className="text-lg font-black text-red-600">{countTinggi}</span>
            </div>
            <p className="text-[11px] text-red-500 mt-1">Deviasi &ge; {ambang.tinggi}% dari rata-rata {ambang.window} data terakhir</p>
          </div>

          <div
            onClick={() => setFilterStatus(filterStatus === 'waspada' ? 'all' : 'waspada')}
            className={clsx(
              'p-3 rounded-xl border cursor-pointer transition-all',
              filterStatus === 'waspada' ? 'border-amber-500 bg-amber-50' : 'border-amber-100 bg-amber-50/50 hover:bg-amber-50'
            )}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-amber-700 flex items-center gap-1">
                <Bell className="w-4 h-4" /> Status Waspada
              </span>
              <span className="text-lg font-black text-amber-600">{countWaspada}</span>
            </div>
            <p className="text-[11px] text-amber-500 mt-1">Deviasi {ambang.waspada}% sampai di bawah {ambang.tinggi}% dari rata-rata {ambang.window} data terakhir</p>
          </div>

          <div
            onClick={() => setFilterStatus(filterStatus === 'normal' ? 'all' : 'normal')}
            className={clsx(
              'p-3 rounded-xl border cursor-pointer transition-all',
              filterStatus === 'normal' ? 'border-green-500 bg-green-50' : 'border-green-100 bg-green-50/50 hover:bg-green-50'
            )}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-green-700 flex items-center gap-1">
                <CheckCircle className="w-4 h-4" /> Status Normal
              </span>
              <span className="text-lg font-black text-green-600">{countNormal}</span>
            </div>
            <p className="text-[11px] text-green-500 mt-1">Tidak ada lonjakan di atas ambang batas</p>
          </div>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner text="Menganalisis indikator early warning..." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredItems.map(item => {
            const ew = item.early_warning || {}
            const isHigh = getKategori(ew.status) === 'tinggi'
            const isWarning = ew.status === 'waspada'
            const satuan = getSatuan(item.komoditas)

            return (
              <div
                key={item.komoditas}
                className={clsx(
                  'card relative border-l-4 overflow-hidden',
                  isHigh ? 'border-l-red-500' : isWarning ? 'border-l-amber-500' : 'border-l-green-500'
                )}
              >
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-bold text-gray-900 text-base">{item.komoditas}</h3>
                    <p className="text-xs text-gray-400 mt-0.5">
                      Pencatatan: {formatTanggal(item.tanggal_terbaru)}
                    </p>
                  </div>
                  <span
                    className={clsx(
                      'text-xs px-2.5 py-1 rounded-full font-bold',
                      isHigh ? 'bg-red-100 text-red-700' : isWarning ? 'bg-amber-100 text-amber-700' : 'bg-green-100 text-green-700'
                    )}
                  >
                    {ew.label || 'Normal'}
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-3 mt-4 pt-3 border-t border-gray-100">
                  <div>
                    <span className="text-[11px] text-gray-400">Harga Terakhir:</span>
                    <p className="text-base font-extrabold text-gray-800">
                      {formatRupiah(item.harga_terbaru, satuan)}
                    </p>
                  </div>
                  <div>
                    <span className="text-[11px] text-gray-400">Deviasi vs Rata-rata {ambang.window} Data Terakhir:</span>
                    <p
                      className={clsx(
                        'text-base font-extrabold flex items-center gap-1',
                        (ew.persen || 0) > 0 ? 'text-red-600' : (ew.persen || 0) < 0 ? 'text-green-600' : 'text-gray-600'
                      )}
                    >
                      {(ew.persen || 0) > 0 ? <ArrowUpRight className="w-4 h-4" /> : <ArrowDownRight className="w-4 h-4" />}
                      {formatPersen(ew.persen)}
                    </p>
                  </div>
                </div>

                {/* Rekomendasi Aksi */}
                <div className="mt-3 text-[11px] bg-gray-50 p-2.5 rounded-lg text-gray-600">
                  <strong>Rekomendasi Kebijakan: </strong>
                  {isHigh
                    ? 'Diperlukan intervensi pasar, inspeksi rantai pasok distributor, atau operasi pasar murah.'
                    : isWarning
                    ? 'Lakukan koordinasi intensif dengan dinas perdagangan dan pantau tren harian secara ketat.'
                    : 'Kondisi pasokan dan distribusi stabil, lanjutkan pemantauan berkala.'}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
