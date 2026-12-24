// Konstanta global aplikasi Enterprise Agri-Intelligence

export const APP_NAME = 'Food Price Intelligence System'
export const APP_NAME_SHORT = 'AGRI-INTEL'
export const PROVINSI_UTAMA = 'Jawa Timur'

export const KOMODITAS_LIST = [
  'Bawang Merah',
  'Bawang Putih',
  'Beras Kualitas Medium I',
  'Cabai Merah',
  'Cabai Rawit',
  'Daging Ayam Ras Segar',
  'Daging Sapi Kualitas I',
  'Minyak Goreng Kemasan Bermerk 1',
  'Gula Pasir Kualitas Premium',
  'Telur Ayam Ras Segar',
]

export const KOMODITAS_COLORS = {
  'Bawang Merah': '#dc2626',
  'Bawang Putih': '#9333ea',
  'Beras Kualitas Medium I': '#16a34a',
  'Cabai Merah': '#ea580c',
  'Cabai Rawit': '#f97316',
  'Daging Ayam Ras Segar': '#ca8a04',
  'Daging Sapi Kualitas I': '#b45309',
  'Minyak Goreng Kemasan Bermerk 1': '#0284c7',
  'Gula Pasir Kualitas Premium': '#db2777',
  'Telur Ayam Ras Segar': '#eab308',
}

export const MODEL_LIST = ['Hybrid LSTM-XGBoost', 'LSTM', 'XGBoost', 'Naive', 'Naive+Drift']

export const MODEL_COLORS = {
  'Hybrid LSTM-XGBoost': '#db2777',
  LSTM: '#7c3aed',
  XGBoost: '#0284c7',
  Naive: '#64748b',
  'Naive+Drift': '#94a3b8',
}

export const EW_STATUS = {
  normal: { label: 'NORMAL', color: 'text-emerald-700', bg: 'bg-emerald-50', badge: 'border-slate-300 text-slate-600 bg-slate-50' },
  waspada: { label: 'WASPADA', color: 'text-amber-700', bg: 'bg-amber-50', badge: 'border-amber-400 text-amber-800 bg-amber-50/70' },
  tekanan: { label: 'TEKANAN', color: 'text-rose-700', bg: 'bg-rose-50', badge: 'border-rose-300 text-rose-700 bg-rose-50/70' },
  turun: { label: 'PENURUNAN', color: 'text-emerald-700', bg: 'bg-emerald-50', badge: 'border-emerald-300 text-emerald-700 bg-emerald-50/70' },
  tidak_cukup: { label: 'DATA KURANG', color: 'text-slate-400', bg: 'bg-slate-50', badge: 'border-slate-200 text-slate-400 bg-slate-50' },
}

export const USER_TYPES = {
  pemerintah_daerah: {
    label: 'Pemerintah Daerah',
    icon: '🏛️',
    logoUrl: '/pemda-jatim.webp',
    role: 'admin',
    description: 'Pengelola sistem — akses penuh manajemen impor CSV, pengguna, & kebijakan',
    badge: 'border-purple-200 text-purple-700 bg-purple-50',
  },
  analis_peneliti: {
    label: 'Analis & Peneliti',
    icon: '🔬',
    role: 'user',
    description: 'Akses eksplorasi analitik prediktif, evaluasi model, & ekspor data',
    badge: 'border-blue-200 text-blue-700 bg-blue-50',
  },
  pelaku_usaha: {
    label: 'Pedagang dan Pengusaha',
    icon: '🏪',
    role: 'user',
    description: 'Pemantauan disparitas harga harian pasar komoditas',
    badge: 'border-amber-200 text-amber-700 bg-amber-50',
  },
  masyarakat_umum: {
    label: 'Masyarakat Umum',
    icon: '👥',
    role: 'user',
    description: 'Transparansi informasi harga pangan pokok & status early warning',
    badge: 'border-slate-200 text-slate-600 bg-slate-50',
  },
}

export const SATUAN = {
  'Minyak Goreng Kemasan Bermerk 1': 'liter',
}
export const getSatuan = (komoditas) => SATUAN[komoditas] ?? 'kg'
