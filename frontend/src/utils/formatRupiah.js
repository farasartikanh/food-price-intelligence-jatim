/**
 * Format angka ke Rupiah Indonesia.
 * Contoh: 13500 → "Rp 13.500"
 */
export function formatRupiah(amount, satuan = '') {
  if (amount == null || isNaN(amount)) return '-'
  const formatted = new Intl.NumberFormat('id-ID', {
    style: 'currency',
    currency: 'IDR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount)
  return satuan ? `${formatted}/${satuan}` : formatted
}

/**
 * Format persentase dengan tanda + atau -
 * Contoh: 5.23 → "+5,23%"
 */
export function formatPersen(value, decimal = 2) {
  if (value == null || isNaN(value)) return '-'
  const sign = value > 0 ? '+' : ''
  return `${sign}${value.toFixed(decimal).replace('.', ',')}%`
}

/**
 * Format angka besar dengan suffix
 * Contoh: 1500000 → "1,5 Jt"
 */
export function formatAngkaPendek(value) {
  if (value == null) return '-'
  if (value >= 1_000_000_000) return `${(value / 1_000_000_000).toFixed(1)} M`
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)} Jt`
  if (value >= 1_000) return `${(value / 1_000).toFixed(1)} Rb`
  return value.toString()
}
