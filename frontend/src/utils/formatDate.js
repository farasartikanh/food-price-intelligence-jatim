/**
 * Format tanggal ke format Indonesia
 */
const BULAN = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agt', 'Sep', 'Okt', 'Nov', 'Des']
const BULAN_PANJANG = ['', 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']

export function formatTanggal(dateStr, panjang = false) {
  if (!dateStr) return '-'
  const d = new Date(dateStr + (dateStr.length === 10 ? 'T00:00:00' : ''))
  const bulan = panjang ? BULAN_PANJANG[d.getMonth() + 1] : BULAN[d.getMonth() + 1]
  return `${d.getDate()} ${bulan} ${d.getFullYear()}`
}

export function formatTanggalPendek(dateStr) {
  if (!dateStr) return '-'
  const d = new Date(dateStr + (dateStr.length === 10 ? 'T00:00:00' : ''))
  return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`
}

export function selisihHari(dateStr1, dateStr2 = new Date().toISOString().slice(0, 10)) {
  const d1 = new Date(dateStr1)
  const d2 = new Date(dateStr2)
  return Math.round((d2 - d1) / (1000 * 60 * 60 * 24))
}
