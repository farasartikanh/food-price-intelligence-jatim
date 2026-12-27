import { Loader2 } from 'lucide-react'

export default function LoadingSpinner({ text = 'Memuat data...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-3 text-gray-400">
      <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
      <p className="text-sm">{text}</p>
    </div>
  )
}
