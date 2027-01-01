import { NavLink } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { USER_TYPES } from '../constants'
import {
  LayoutDashboard, TrendingUp, BarChart4, Compass,
  Cpu, AlertTriangle, Users, FileSpreadsheet, SlidersHorizontal,
  ShieldCheck, X, ChevronRight, Landmark
} from 'lucide-react'
import clsx from 'clsx'

const navAnalytics = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard Eksekutif' },
  { to: '/bi', icon: BarChart4, label: 'Business Intelligence' },
  { to: '/historis', icon: TrendingUp, label: 'Analisis Historis' },
  { to: '/perbandingan', icon: Compass, label: 'Disparitas & Komparasi' },
  { to: '/prediksi', icon: BarChart4, label: 'Prediksi Harga Pangan' },
  { to: '/early-warning', icon: AlertTriangle, label: 'Sistem Early Warning' },
]

const navAdmin = [
  { to: '/admin/pengguna', icon: Users, label: 'Manajemen Akun' },
  { to: '/admin/pengaturan', icon: SlidersHorizontal, label: 'Parameter Sistem' },
]

export default function Sidebar({ open, onClose }) {
  const { user, isAdmin, isGuest, userType } = useAuth()
  const typeInfo = isGuest
    ? { label: 'Akses Tanpa Akun', icon: '👤', logoUrl: null }
    : (USER_TYPES[userType] ?? USER_TYPES.masyarakat_umum)

  return (
    <aside
      className={clsx(
        'fixed inset-y-0 left-0 z-40 w-64 bg-white dark:bg-[#090D16] text-slate-800 dark:text-slate-300 border-r border-slate-200 dark:border-slate-800 flex flex-col transition-all duration-200 ease-in-out shadow-sm',
        'lg:static lg:translate-x-0',
        open ? 'translate-x-0' : '-translate-x-full'
      )}
    >
      {/* Brand Header */}
      <div className="px-5 py-5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between bg-slate-50/50 dark:bg-[#0B1120]">
        <div className="flex items-center gap-3">
          <img
            src="/logo.jpg"
            alt="Food Price Intelligence"
            className="w-11 h-11 rounded-xl object-contain bg-white p-0.5 shadow-md border border-slate-200 dark:border-slate-700 shrink-0"
          />
          <div className="min-w-0">
            <h1 className="font-extrabold text-[13px] tracking-tight text-slate-900 dark:text-white leading-tight">
              Food Price Intelligence
            </h1>
            <p className="text-[11px] text-emerald-700 dark:text-emerald-400 font-bold font-mono tracking-wider mt-0.5">
              Jawa Timur
            </p>
          </div>
        </div>

        <button
          onClick={onClose}
          className="lg:hidden p-1 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-800 text-slate-500"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* User Role Card */}
      <div className="px-4 py-3 mx-3 my-3 bg-slate-100/80 dark:bg-[#0F172A] rounded-xl border border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-lg bg-emerald-500/10 dark:bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center text-base shrink-0 overflow-hidden p-0.5">
            {typeInfo.logoUrl ? (
              <img src={typeInfo.logoUrl} alt={typeInfo.label} className="w-full h-full object-contain" />
            ) : (
              typeInfo.icon
            )}
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-bold text-slate-900 dark:text-white tracking-wide truncate">
              {user?.username}
            </p>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 font-semibold truncate mt-0.5">
              {typeInfo.label}
            </p>
          </div>
        </div>
        {isAdmin && (
          <div className="mt-2.5 pt-2 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between text-[10px] text-emerald-700 dark:text-emerald-400 font-bold font-mono">
            <span className="flex items-center gap-1">
              <ShieldCheck className="w-3.5 h-3.5" /> Pemerintah Daerah
            </span>
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
          </div>
        )}
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 overflow-y-auto px-3 py-2 space-y-6">
        <div>
          <p className="px-3 text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest font-mono mb-2">
            Analitik Komoditas
          </p>
          <div className="space-y-1">
            {navAnalytics.map((item) => {
              const Icon = item.icon
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={onClose}
                  className={({ isActive }) =>
                    clsx(
                      'flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-bold transition-all duration-150 group',
                      isActive
                        ? 'bg-emerald-50 dark:bg-emerald-600/25 text-emerald-800 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-500/40 shadow-xs'
                        : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800/60'
                    )
                  }
                >
                  <div className="flex items-center gap-2.5">
                    <Icon className="w-4 h-4 shrink-0 transition-colors" />
                    <span>{item.label}</span>
                  </div>
                  <ChevronRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                </NavLink>
              )
            })}
          </div>
        </div>

        {/* Khusus Administrator / Pemda */}
        {isAdmin && (
          <div>
            <p className="px-3 text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest font-mono mb-2">
              Tata Kelola Data
            </p>
            <div className="space-y-1">
              {navAdmin.map((item) => {
                const Icon = item.icon
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    onClick={onClose}
                    className={({ isActive }) =>
                      clsx(
                        'flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-bold transition-all duration-150 group',
                        isActive
                          ? 'bg-emerald-50 dark:bg-emerald-600/25 text-emerald-800 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-500/40 shadow-xs'
                          : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800/60'
                      )
                    }
                  >
                    <div className="flex items-center gap-2.5">
                      <Icon className="w-4 h-4 shrink-0" />
                      <span>{item.label}</span>
                    </div>
                    <ChevronRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </NavLink>
                )
              })}
            </div>
          </div>
        )}
      </nav>

      {/* Footer Info */}
      <div className="p-4 border-t border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-[#070B12]">
        <div className="flex items-center justify-between text-[11px] text-slate-600 dark:text-slate-400 font-mono">
          <span className="flex items-center gap-1.5 font-bold">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulseGlow" />
            PIHPS JAWA TIMUR
          </span>
          <span className="text-[10px] text-slate-400 dark:text-slate-500">v2.4</span>
        </div>
      </div>
    </aside>
  )
}
