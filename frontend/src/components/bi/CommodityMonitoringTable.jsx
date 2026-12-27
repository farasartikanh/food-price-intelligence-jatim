import { useState, useMemo } from 'react'
import { formatRupiah, formatPersen } from '../../utils/formatRupiah'
import { formatTanggal } from '../../utils/formatDate'
import clsx from 'clsx'

function Sparkline({ data = [], isUp = true }) {
  if (!data || data.length < 2) {
    return <div className="w-24 h-6 bg-slate-100 dark:bg-slate-800 rounded" />
  }

  const values = data.map(d => d.val)
  const min = Math.min(...values)
  const max = Math.max(...values)
  const range = max - min || 1

  const width = 100
  const height = 28
  const points = values.map((val, idx) => {
    const x = (idx / (values.length - 1)) * width
    const y = height - 3 - ((val - min) / range) * (height - 6)
    return `${x},${y}`
  })

  const pathD = `M ${points.join(' L ')}`
  const fillD = `${pathD} L ${width},${height} L 0,${height} Z`

  const strokeColor = isUp ? '#D97706' : '#0D9488'
  const gradientId = `spk-${Math.random().toString(36).substr(2, 9)}`

  return (
    <div className="w-24 h-6 inline-block overflow-hidden">
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-full">
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={strokeColor} stopOpacity={0.25} />
            <stop offset="100%" stopColor={strokeColor} stopOpacity={0.0} />
          </linearGradient>
        </defs>
        <path d={fillD} fill={`url(#${gradientId})`} />
        <path
          d={pathD}
          fill="none"
          stroke={strokeColor}
          strokeWidth="1.8"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  )
}

function StatusTag({ status, label }) {
  const styles = {
    tekanan: 'border-rose-400 text-rose-800 dark:text-rose-300 bg-rose-50 dark:bg-rose-950/40',
    waspada: 'border-amber-400 text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40',
    turun: 'border-emerald-400 text-emerald-800 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/40',
    normal: 'border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-slate-900',
  }[status] || 'border-slate-300 text-slate-600 bg-slate-50'

  return (
    <span
      className={clsx(
        'px-2.5 py-0.5 rounded text-[10px] font-bold border tracking-wider font-mono inline-block shadow-2xs',
        styles
      )}
    >
      {label || 'NORMAL'}
    </span>
  )
}

export default function CommodityMonitoringTable({ items = [] }) {
  const [sortMode, setSortMode] = useState('7hari')

  const sortedItems = useMemo(() => {
    const list = [...items]
    if (sortMode === '7hari') {
      return list.sort((a, b) => Math.abs(b.perubahan_7hari_pct || 0) - Math.abs(a.perubahan_7hari_pct || 0))
    }
    if (sortMode === 'az') {
      return list.sort((a, b) => a.komoditas.localeCompare(b.komoditas))
    }
    return list
  }, [items, sortMode])

  return (
    <div className="bg-white dark:bg-[#0F172A] rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm overflow-hidden transition-colors">
      {/* Table Toolbar */}
      <div className="px-5 py-3 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between bg-slate-50/70 dark:bg-slate-900/60">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setSortMode('7hari')}
            className={clsx(
              'px-3 py-1.5 rounded-lg text-xs font-bold transition-all',
              sortMode === '7hari'
                ? 'bg-white dark:bg-slate-800 text-slate-900 dark:text-white border border-slate-300 dark:border-slate-700 shadow-xs'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            )}
          >
            Perpindahan Terbesar
          </button>
          <button
            onClick={() => setSortMode('az')}
            className={clsx(
              'px-3 py-1.5 rounded-lg text-xs font-bold transition-all',
              sortMode === 'az'
                ? 'bg-white dark:bg-slate-800 text-slate-900 dark:text-white border border-slate-300 dark:border-slate-700 shadow-xs'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            )}
          >
            Nama Komoditas
          </button>
        </div>

        <span className="text-[11px] font-mono text-slate-500 dark:text-slate-400 hidden sm:block font-bold">
          TOTAL: 10 KOMODITAS STRATEGIS JAWA TIMUR
        </span>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-slate-200 dark:border-slate-800 text-[11px] font-bold text-slate-600 dark:text-slate-400 font-mono uppercase tracking-wider bg-slate-100/70 dark:bg-slate-900/40">
              <th className="py-3 px-5">KOMODITI</th>
              <th className="py-3 px-5 text-right">HARGA TERBARU</th>
              <th className="py-3 px-5">DIAMATI</th>
              <th className="py-3 px-5 text-right">7 HARI</th>
              <th className="py-3 px-5 text-right">30 HARI</th>
              <th className="py-3 px-5 text-center">KECENDERUNGAN</th>
              <th className="py-3 px-5 text-center">STATUS SISTEM</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80 font-sans">
            {sortedItems.map((item) => {
              const is7Up = (item.perubahan_7hari_pct || 0) > 0
              const is30Up = (item.perubahan_30hari_pct || 0) > 0

              return (
                <tr
                  key={item.komoditas}
                  className="hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors group"
                >
                  {/* Komoditi */}
                  <td className="py-3.5 px-5">
                    <div className="flex items-baseline gap-2">
                      <span className="font-extrabold text-slate-900 dark:text-white text-sm group-hover:text-emerald-700 dark:group-hover:text-emerald-400 transition-colors">
                        {item.komoditas}
                      </span>
                      <span className="text-slate-500 dark:text-slate-400 text-xs font-medium font-mono">
                        {item.sub_nama}
                      </span>
                    </div>
                    <span className="text-[10px] text-slate-500 dark:text-slate-400 font-bold tracking-wide uppercase mt-0.5 block font-mono">
                      {item.kategori}
                    </span>
                  </td>

                  {/* Harga Terbaru */}
                  <td className="py-3.5 px-5 text-right">
                    <span className="font-black text-slate-900 dark:text-white text-sm font-mono tracking-tight">
                      {formatRupiah(item.harga_terbaru)}
                    </span>
                    <span className="text-slate-500 dark:text-slate-400 text-xs font-semibold ml-1">
                      / {item.satuan}
                    </span>
                  </td>

                  {/* Diamati */}
                  <td className="py-3.5 px-5 text-xs font-bold text-slate-700 dark:text-slate-300">
                    {item.tanggal_terbaru ? formatTanggal(item.tanggal_terbaru) : '-'}
                  </td>

                  {/* 7 Hari */}
                  <td className="py-3.5 px-5 text-right">
                    <span
                      className={clsx(
                        'font-bold text-xs font-mono',
                        is7Up ? 'text-amber-700 dark:text-amber-400' : 'text-slate-700 dark:text-slate-300'
                      )}
                    >
                      {formatPersen(item.perubahan_7hari_pct)}
                    </span>
                  </td>

                  {/* 30 Hari */}
                  <td className="py-3.5 px-5 text-right">
                    <span
                      className={clsx(
                        'font-bold text-xs font-mono',
                        is30Up ? 'text-amber-700 dark:text-amber-400' : 'text-slate-700 dark:text-slate-300'
                      )}
                    >
                      {formatPersen(item.perubahan_30hari_pct)}
                    </span>
                  </td>

                  {/* Sparkline */}
                  <td className="py-3.5 px-5 text-center">
                    <Sparkline data={item.sparkline} isUp={is7Up} />
                  </td>

                  {/* Status Badge */}
                  <td className="py-3.5 px-5 text-center">
                    <StatusTag
                      status={item.early_warning?.status}
                      label={item.early_warning?.label}
                    />
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
