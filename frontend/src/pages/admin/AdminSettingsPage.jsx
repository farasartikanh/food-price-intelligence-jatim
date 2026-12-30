import { useState, useEffect } from 'react'
import { adminApi } from '../../api/predictionAdminApi'
import LoadingSpinner from '../../components/common/LoadingSpinner'
import {
  Settings, Sliders, ShieldAlert, CheckCircle2,
  AlertCircle, Save, Info, Upload
} from 'lucide-react'

export default function AdminSettingsPage() {
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({
    threshold_waspada: 5.0,
    threshold_tinggi: 10.0,
    window_hari: 30,
  })
  const [lastUpdated, setLastUpdated] = useState(null)
  const [successMsg, setSuccessMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')

  const [csvFile, setCsvFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [uploadMsg, setUploadMsg] = useState('')
  const [uploadError, setUploadError] = useState('')
  const [uploadLogs, setUploadLogs] = useState([])

  const handleUpload = async (e) => {
    e.preventDefault()
    setUploadMsg('')
    setUploadError('')
    setUploadLogs([])

    if (!csvFile) {
      setUploadError('Pilih file CSV terlebih dahulu.')
      return
    }

    const formData = new FormData()
    formData.append('file', csvFile)

    setUploading(true)
    try {
      const res = await adminApi.importPricesCsv(formData)
      setUploadMsg(res.data.pesan)
      setUploadLogs(res.data.ringkasan?.error_logs || [])
    } catch (err) {
      setUploadError(err.response?.data?.detail || 'Gagal mengunggah file.')
    } finally {
      setUploading(false)
    }
  }

  const fetchSettings = async () => {
    setLoading(true)
    try {
      const res = await adminApi.getEarlyWarningSetting()
      setForm({
        threshold_waspada: res.data.threshold_waspada,
        threshold_tinggi: res.data.threshold_tinggi,
        window_hari: res.data.window_hari,
      })
      setLastUpdated(res.data.updated_at)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchSettings()
  }, [])

  const handleSave = async (e) => {
    e.preventDefault()
    setErrorMsg('')
    setSuccessMsg('')

    if (form.threshold_waspada >= form.threshold_tinggi) {
      setErrorMsg('Threshold Waspada harus lebih kecil dari Threshold Tinggi.')
      return
    }

    setSubmitting(true)
    try {
      await adminApi.updateEarlyWarningSetting(form)
      setSuccessMsg('Pengaturan ambang batas Early Warning berhasil diperbarui.')
      fetchSettings()
    } catch (err) {
      setErrorMsg(err.response?.data?.detail || 'Gagal menyimpan pengaturan.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Header */}
      <div className="card">
        <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
          <Settings className="w-5 h-5 text-primary-600" />
          Pengaturan Sistem & Early Warning
        </h1>
        <p className="text-xs text-gray-500 mt-1">
          Konfigurasi sensitivitas deteksi dini lonjakan harga pangan di wilayah Jawa Timur
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Form Pengaturan */}
        <div className="card lg:col-span-2 space-y-4">
          <h2 className="section-title flex items-center gap-2">
            <Sliders className="w-4 h-4 text-primary-600" /> Parameter Ambang Batas
          </h2>

          {successMsg && (
            <div className="p-3 bg-green-50 text-green-700 text-xs rounded-xl flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>{successMsg}</span>
            </div>
          )}

          {errorMsg && (
            <div className="p-3 bg-red-50 text-red-700 text-xs rounded-xl flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{errorMsg}</span>
            </div>
          )}

          {loading ? (
            <LoadingSpinner text="Memuat konfigurasi..." />
          ) : (
            <form onSubmit={handleSave} className="space-y-4">
              <div>
                <label className="label-text">
                  Ambang Batas Waspada (%)
                </label>
                <div className="relative mt-1">
                  <input
                    type="number"
                    step="0.1"
                    min="1"
                    max="50"
                    required
                    value={form.threshold_waspada}
                    onChange={(e) => setForm({ ...form, threshold_waspada: parseFloat(e.target.value) })}
                    className="input-field"
                  />
                </div>
                <p className="text-[11px] text-gray-400 mt-1">
                  Komoditas ditandai status 'Waspada' jika harga menyimpang di atas persentase ini (Rekomendasi: 5.0%)
                </p>
              </div>

              <div>
                <label className="label-text">
                  Ambang Batas Tinggi (%)
                </label>
                <div className="relative mt-1">
                  <input
                    type="number"
                    step="0.1"
                    min="2"
                    max="100"
                    required
                    value={form.threshold_tinggi}
                    onChange={(e) => setForm({ ...form, threshold_tinggi: parseFloat(e.target.value) })}
                    className="input-field"
                  />
                </div>
                <p className="text-[11px] text-gray-400 mt-1">
                  Komoditas ditandai status 'Tinggi' jika harga menyimpang di atas persentase ini (Rekomendasi: 10.0%)
                </p>
              </div>

              <div>
                <label className="label-text">
                  Jendela Observasi Historis (Jumlah Data)
                </label>
                <div className="relative mt-1">
                  <input
                    type="number"
                    step="1"
                    min="7"
                    max="180"
                    required
                    value={form.window_hari}
                    onChange={(e) => setForm({ ...form, window_hari: parseInt(e.target.value) })}
                    className="input-field"
                  />
                </div>
                <p className="text-[11px] text-gray-400 mt-1">
                  Jumlah data pengamatan terakhir yang digunakan untuk menghitung moving average (Rekomendasi: 30 data)
                </p>
              </div>

              {lastUpdated && (
                <p className="text-[11px] text-gray-400">
                  Terakhir diperbarui: {lastUpdated}
                </p>
              )}

              <button
                type="submit"
                disabled={submitting}
                className="btn-primary w-full justify-center py-2.5 text-sm"
              >
                <Save className="w-4 h-4" />
                {submitting ? 'Menyimpan...' : 'Simpan Pengaturan'}
              </button>
            </form>
          )}
        </div>

        {/* Informasi Pedoman */}
        <div className="card space-y-3">
          <h2 className="section-title flex items-center gap-1.5 text-base">
            <Info className="w-4 h-4 text-blue-600" /> Petunjuk Ambang Batas
          </h2>
          <div className="space-y-2 text-xs text-gray-600 leading-relaxed">
            <p>
              <strong>Metode Perhitungan:</strong>
              <br />
              Sistem menghitung nilai rata-rata bergerak (moving average) dari sejumlah data pengamatan terakhir sesuai isian jendela observasi.
            </p>
            <div className="bg-gray-50 p-2.5 rounded-lg border border-gray-100 font-mono text-[10px]">
              Deviasi (%) = ((Harga - Rata-rata) / Rata-rata) * 100
            </div>
            <p>
              <strong>Normal:</strong> Deviasi &lt; Waspada
            </p>
            <p>
              <strong>Waspada:</strong> Waspada &le; Deviasi &lt; Tinggi
            </p>
            <p>
              <strong>Tinggi:</strong> Deviasi &ge; Tinggi
            </p>
          </div>
        </div>
      </div>

      {/* Impor Data CSV */}
      <div className="card space-y-3">
        <h2 className="section-title flex items-center gap-2">
          <Upload className="w-4 h-4 text-primary-600" /> Impor Data Harga (CSV)
        </h2>
        <p className="text-xs text-gray-500">
          Kolom wajib: tanggal, komoditas, harga. Kolom tambahan: wilayah, satuan, sumber_data.
          Data dengan tanggal, komoditas, dan sumber yang sama akan diperbarui.
        </p>

        {uploadMsg && (
          <div className="p-3 bg-green-50 text-green-700 text-xs rounded-xl flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            <span>{uploadMsg}</span>
          </div>
        )}

        {uploadError && (
          <div className="p-3 bg-red-50 text-red-700 text-xs rounded-xl flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{uploadError}</span>
          </div>
        )}

        {uploadLogs.length > 0 && (
          <ul className="text-[11px] text-red-600 list-disc pl-4">
            {uploadLogs.map((log) => <li key={log}>{log}</li>)}
          </ul>
        )}

        <form onSubmit={handleUpload} className="flex flex-col sm:flex-row gap-3">
          <input
            type="file"
            accept=".csv"
            onChange={(e) => setCsvFile(e.target.files[0] || null)}
            className="input-field flex-1"
          />
          <button
            type="submit"
            disabled={uploading}
            className="btn-primary justify-center px-5 py-2.5 text-sm"
          >
            <Upload className="w-4 h-4" />
            {uploading ? 'Mengunggah...' : 'Unggah CSV'}
          </button>
        </form>
      </div>
    </div>
  )
}
