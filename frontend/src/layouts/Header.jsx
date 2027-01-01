import { useAuth } from '../auth/AuthContext'
import { USER_TYPES } from '../constants'
import { Menu, LogOut, ChevronDown } from 'lucide-react'
import { useState } from 'react'

export default function Header({ onMenuClick }) {
  const { user, isAdmin, isGuest, userType, logout } = useAuth()
  const [showMenu, setShowMenu] = useState(false)
  const typeInfo = isGuest
    ? { label: 'Akses Tamu', icon: '👤', logoUrl: null }
    : (USER_TYPES[userType] ?? USER_TYPES.masyarakat_umum)

  return (
    <header className="bg-white/95 dark:bg-[#0B1120]/95 backdrop-blur-md border-b border-slate-200 dark:border-slate-800 px-6 py-3 flex items-center justify-between sticky top-0 z-30 shadow-xs transition-colors duration-200">
      {/* Kiri */}
      <div className="flex items-center gap-4">
        <button
          onClick={onMenuClick}
          className="lg:hidden p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-600 dark:text-slate-300 transition-colors"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-3">
          <div className="hidden sm:flex items-center gap-2 bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 px-3.5 py-1.5 rounded-lg text-xs font-mono text-slate-700 dark:text-slate-300">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulseGlow" />
            <span className="font-bold text-slate-900 dark:text-white">DATA TERKINI:</span>
            <span>Intelijen Harga Pangan Jawa Timur (PIHPS)</span>
          </div>
        </div>
      </div>

      {/* Kanan */}
      <div className="flex items-center gap-3">
        {/* Badge Tipe Pengguna */}
        <div className="hidden sm:flex items-center gap-2 px-3 py-1 bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-full text-xs font-semibold text-slate-800 dark:text-slate-200">
          {typeInfo.logoUrl ? (
            <img src={typeInfo.logoUrl} alt={typeInfo.label} className="w-4 h-4 object-contain" />
          ) : (
            <span>{typeInfo.icon}</span>
          )}
          <span>{typeInfo.label}</span>
          {isAdmin && (
            <span className="bg-emerald-600 text-white text-[9px] font-bold px-1.5 py-0.2 rounded-full uppercase">
              Admin
            </span>
          )}
        </div>

        {/* User Profile Dropdown */}
        <div className="relative">
          <button
            onClick={() => setShowMenu(!showMenu)}
            className="flex items-center gap-2.5 p-1.5 pr-2.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 border border-transparent hover:border-slate-200 dark:hover:border-slate-700 transition-all"
          >
            <div className="w-8 h-8 rounded-lg bg-slate-900 dark:bg-emerald-600 text-white font-bold text-xs flex items-center justify-center font-mono shadow-sm">
              {user?.username?.[0]?.toUpperCase()}
            </div>
            <span className="hidden md:block text-xs font-bold text-slate-800 dark:text-white">{user?.username}</span>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
          </button>

          {showMenu && (
            <div className="absolute right-0 mt-2 w-52 bg-white dark:bg-slate-900 rounded-xl shadow-lg border border-slate-200 dark:border-slate-800 py-1.5 z-50 animate-slide-up">
              <div className="px-4 py-2.5 border-b border-slate-100 dark:border-slate-800">
                <p className="text-xs font-bold text-slate-900 dark:text-white">{user?.username}</p>
                <p className="text-[11px] text-slate-400 font-mono mt-0.5">{user?.email || 'Pengguna Terdaftar'}</p>
              </div>
              <button
                onClick={() => { logout(); setShowMenu(false) }}
                className="w-full flex items-center gap-2 px-4 py-2 text-xs font-semibold text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition-colors"
              >
                <LogOut className="w-4 h-4" />
                Keluar dari Sistem
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  )
}
