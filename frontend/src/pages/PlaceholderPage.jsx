import { BarChart3, Construction } from 'lucide-react'

export default function PlaceholderPage({ title, icon: Icon = Construction }) {
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] text-center animate-fade-in">
      <div className="w-20 h-20 bg-primary-50 rounded-3xl flex items-center justify-center mb-5">
        <Icon className="w-10 h-10 text-primary-400" />
      </div>
      <h2 className="text-xl font-bold text-gray-700 mb-2">{title}</h2>
      <p className="text-gray-400 text-sm max-w-xs">
        Halaman ini sedang dalam pengembangan dan akan tersedia pada tahap berikutnya.
      </p>
    </div>
  )
}
