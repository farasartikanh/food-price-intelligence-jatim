import { useEffect, useState } from 'react'
import { metadataApi } from '../../api/dashboardApi'
import { AlertTriangle } from 'lucide-react'

export default function DummyDataBanner() {
  const [isDummy, setIsDummy] = useState(false)

  useEffect(() => {
    metadataApi.getDataStatus()
      .then(res => {
        // Banner hanya tampil jika seluruh data adalah dummy atau belum ada data riil sama sekali
        if (res.data?.only_dummy || (res.data?.has_dummy_data && !res.data?.has_actual_data)) {
          setIsDummy(true)
        } else {
          setIsDummy(false)
        }
      })
      .catch(() => {})
  }, [])

  if (!isDummy) return null

  return (
    <div className="bg-gradient-to-r from-amber-500 to-orange-500 text-white px-4 py-2.5 flex items-center gap-2 text-sm font-medium">
      <AlertTriangle className="w-4 h-4 shrink-0 animate-pulse" />
      <span>
        ⚠️ <strong>MODE DATA DUMMY</strong> — Data yang ditampilkan bukan data aktual PIHPS.
        Hanya untuk demonstrasi dan pengujian sistem.
      </span>
    </div>
  )
}
