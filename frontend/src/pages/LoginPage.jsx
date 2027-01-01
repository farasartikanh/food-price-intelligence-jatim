import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { authApi } from '../api/authApi'
import {
  ShieldCheck, Eye, EyeOff, FlaskConical, Store,
  Users, ArrowRight, CheckCircle2, Lock, AlertTriangle,
  UserPlus, KeyRound, X
} from 'lucide-react'
import clsx from 'clsx'

const DEMO_ROLES = [
  {
    type: 'pemerintah_daerah',
    icon: ShieldCheck,
    logoUrl: '/pemda-jatim.webp',
    badge: 'ADMIN / PENGELOLA',
    label: 'Pemerintah Daerah',
    desc: 'Pengelola kebijakan, impor data PIHPS, & pengaturan sistem',
    manualOnly: true,
    demo: null,
  },
  {
    type: 'analis_peneliti',
    icon: FlaskConical,
    badge: 'AKSES ANALITIK',
    label: 'Analis & Peneliti',
    desc: 'Eksplorasi tren historis, evaluasi prediksi, & ekspor data',
    demo: { user: 'analis', pass: 'Analis123!' },
  },
  {
    type: 'pelaku_usaha',
    icon: Store,
    badge: 'AKSES PASAR',
    label: 'Pedagang dan Pengusaha',
    desc: 'Pemantauan komparasi harga pasar & selisih antar komoditas',
    demo: { user: 'pedagang dan pengusaha', pass: 'pedagang123' },
  },
  {
    type: 'masyarakat_umum',
    icon: Users,
    badge: 'PUBLIK',
    label: 'Masyarakat Umum',
    desc: 'Informasi harga pangan harian & peringatan dini kenaikan harga',
    demo: { user: 'masyarakat', pass: 'masyarakat123' },
  },
]

export default function LoginPage() {
  const navigate = useNavigate()
  const { login, register } = useAuth()

  const [form, setForm] = useState({ username: '', password: '' })
  const [showPass, setShowPass] = useState(false)
  const [capsLockOn, setCapsLockOn] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [demoNotice, setDemoNotice] = useState('')

  // Modal Lupa Kata Sandi (OTP 6 Digit via Email SMTP)
  const [showForgot, setShowForgot] = useState(false)
  const [forgotIdentifier, setForgotIdentifier] = useState('')
  const [forgotStep, setForgotStep] = useState(1) // 1: input email, 2: input kode + sandi baru, 3: sukses
  const [forgotMsg, setForgotMsg] = useState('')
  const [forgotError, setForgotError] = useState('')
  const [forgotLoading, setForgotLoading] = useState(false)
  const [resetCode, setResetCode] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')

  // Modal Daftar Akun Baru (Masyarakat Umum & Pelaku Usaha Pangan)
  const [showRegister, setShowRegister] = useState(false)
  const [regForm, setRegForm] = useState({
    username: '',
    email: '',
    password: '',
    user_type: 'masyarakat_umum',
  })
  const [regError, setRegError] = useState('')
  const [regLoading, setRegLoading] = useState(false)

  const handleKeyCheck = (e) => {
    if (typeof e.getModifierState === 'function') {
      setCapsLockOn(e.getModifierState('CapsLock'))
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(form.username, form.password)
      navigate('/dashboard')
    } catch (err) {
      if (!err.response) {
        setError('Tidak dapat terhubung ke server. Pastikan layanan backend sudah berjalan.')
      } else if (err.response.status === 401) {
        setError('Username atau kata sandi tidak cocok. Periksa kembali penulisan (huruf besar/kecil).')
      } else {
        setError(err.response?.data?.detail || 'Gagal masuk ke sistem. Silakan coba lagi.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleSelectRole = (role) => {
    if (role.manualOnly || !role.demo) {
      setForm({ username: '', password: '' })
      setError('')
      setDemoNotice('Akun Pemerintah Daerah (Admin) tidak dapat diisi otomatis. Silakan masukkan username dan kata sandi secara manual.')
      return
    }
    setForm({ username: role.demo.user, password: role.demo.pass })
    setError('')
    setDemoNotice(`Akun demo "${role.label}" (${role.demo.user}) telah diisi otomatis. Klik Masuk untuk melanjutkan.`)
  }

  const handleGuestLogin = async () => {
    setError('')
    setLoading(true)
    try {
      await login('masyarakat', 'masyarakat123')
      navigate('/dashboard')
    } catch (err) {
      if (!err.response) {
        setError('Akses tamu sementara tidak tersedia. Pastikan backend aktif.')
      } else {
        setError(err.response?.data?.detail || 'Akses tamu sementara tidak tersedia.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleRegisterSubmit = async (e) => {
    e.preventDefault()
    setRegError('')
    setRegLoading(true)
    try {
      await register(regForm)
      navigate('/dashboard')
    } catch (err) {
      setRegError(err.response?.data?.detail || 'Pendaftaran gagal. Periksa kembali data Anda.')
    } finally {
      setRegLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex bg-[#F8FAFC] text-slate-900">
      {/* Panel Kiri — Informasi Sistem */}
      <div className="hidden lg:flex w-7/12 flex-col justify-between p-12 relative overflow-hidden bg-gradient-to-br from-emerald-50 via-white to-slate-50 border-r border-slate-200">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-emerald-400/15 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute bottom-10 right-10 w-80 h-80 bg-teal-400/10 rounded-full blur-3xl pointer-events-none" />

        {/* Brand Logo */}
        <div className="flex items-center gap-3 relative z-10">
          <img
            src="/logo.jpg"
            alt="Food Price Intelligence"
            className="w-12 h-12 rounded-xl object-contain bg-white p-0.5 border border-slate-200 shadow-md shrink-0"
          />
          <div>
            <span className="font-extrabold text-base tracking-tight text-slate-900 block">
              Food Price Intelligence
            </span>
            <p className="text-xs text-emerald-700 font-mono font-bold">Provinsi Jawa Timur</p>
          </div>
        </div>

        {/* Center Copy — Bahasa yang ramah pengguna non-teknis */}
        <div className="max-w-xl relative z-10 space-y-6">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-emerald-50 border border-emerald-200 text-xs font-semibold text-emerald-800">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulseGlow" />
            PEMANTAUAN &amp; PREDIKSI HARGA PANGAN JAWA TIMUR
          </div>

          <h1 className="text-4xl xl:text-5xl font-black text-slate-900 leading-tight tracking-tight">
            Sistem Informasi &amp; Prediksi Harga Pangan Jawa Timur.
          </h1>

          <p className="text-slate-700 text-base leading-relaxed">
            Platform berbasis data PIHPS Bank Indonesia untuk memantau harga pangan harian, mendeteksi lonjakan harga lebih awal, dan memproyeksikan tren harga ke depan bagi masyarakat, pelaku usaha, dan pemerintah daerah.
          </p>

          <div className="grid grid-cols-2 gap-3 pt-4 border-t border-slate-200 text-xs font-semibold text-slate-700">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>10 Komoditas Pokok Jawa Timur</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>Prediksi Harga 3 s.d. 365 Hari</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>Akses Sesuai Peran Pengguna</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>Data Aktual Resmi PIHPS</span>
            </div>
          </div>
        </div>

        <div className="relative z-10 text-xs text-slate-600 font-medium">
          © 2026 Proyek Capstone S1 Teknik Informatika · Informasi Harga Pangan Provinsi Jawa Timur
        </div>
      </div>

      {/* Panel Kanan — Form Login */}
      <div className="w-full lg:w-5/12 flex items-center justify-center p-6 sm:p-10 bg-white overflow-y-auto">
        <div className="w-full max-w-md space-y-5">
          <div>
            <h2 className="text-2xl font-black text-slate-900 tracking-tight">Portal Akses Pengguna</h2>
          </div>

          {/* Role Cards Quick Select — Label Kredensial Demo & Indikator Aktif Jelas */}
          <div className="space-y-2">
            <div className="flex items-center justify-end">
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                Otomatis Terisi
              </span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              {DEMO_ROLES.map((role) => {
                const Icon = role.icon
                const isSelected = role.demo ? form.username === role.demo.user : false
                return (
                  <button
                    key={role.type}
                    type="button"
                    onClick={() => handleSelectRole(role)}
                    className={clsx(
                      'p-3 rounded-xl text-left transition-all flex flex-col justify-between relative',
                      isSelected
                        ? 'bg-emerald-50 border-2 border-emerald-600 ring-2 ring-emerald-500/20 text-slate-900 shadow-sm'
                        : role.manualOnly
                        ? 'bg-amber-50/50 border border-amber-200 text-slate-700 hover:border-amber-300 hover:bg-amber-50'
                        : 'bg-slate-50 border border-slate-200 text-slate-700 hover:border-slate-400 hover:bg-slate-100/80'
                    )}
                  >
                    <div>
                      <div className="flex items-center justify-between mb-1.5">
                        {role.logoUrl ? (
                          <img src={role.logoUrl} alt={role.label} className="w-5 h-5 object-contain" />
                        ) : (
                          <Icon className={clsx('w-4 h-4', isSelected ? 'text-emerald-700' : 'text-slate-600')} />
                        )}
                        <div className="flex items-center gap-1">
                          <span className={clsx(
                            'text-[9px] font-bold px-1.5 py-0.5 rounded',
                            isSelected
                              ? 'bg-emerald-200/80 text-emerald-900'
                              : role.manualOnly
                              ? 'bg-amber-100 text-amber-800'
                              : 'bg-slate-200 text-slate-700'
                          )}>
                            {role.badge}
                          </span>
                          {role.manualOnly && (
                            <Lock className="w-3.5 h-3.5 text-amber-700 shrink-0" title="Login Manual" />
                          )}
                          {isSelected && (
                            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                          )}
                        </div>
                      </div>
                      <p className="text-xs font-bold leading-tight text-slate-900">{role.label}</p>
                    </div>
                    <p className="text-[11px] text-slate-600 leading-snug mt-1.5">
                      {role.desc}
                    </p>
                    {role.manualOnly && (
                      <p className="text-[10px] font-semibold text-amber-700 mt-1.5 flex items-center gap-1">
                        <Lock className="w-3 h-3" /> Login Manual (Tidak Otomatis)
                      </p>
                    )}
                  </button>
                )
              })}
            </div>

            {demoNotice && (
              <div className="p-2.5 rounded-lg bg-emerald-50 border border-emerald-200 text-[11px] text-emerald-800 font-medium">
                {demoNotice}
              </div>
            )}
          </div>

          <form onSubmit={handleSubmit} className="space-y-3.5 pt-1">
            {error && (
              <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-start gap-2">
                <Lock className="w-4 h-4 shrink-0 text-rose-600 mt-0.5" />
                <span>{error}</span>
              </div>
            )}

            <div>
              <label className="text-[11px] font-bold text-slate-700 uppercase tracking-wider block mb-1">
                Username Akun
              </label>
              <input
                type="text"
                required
                value={form.username}
                onChange={(e) => {
                  setForm({ ...form, username: e.target.value })
                  setDemoNotice('')
                }}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 text-xs text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-500/30 focus:border-emerald-600 transition-all"
                placeholder="Masukkan username"
              />
            </div>

            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="text-[11px] font-bold text-slate-700 uppercase tracking-wider">
                  Kata Sandi
                </label>
                <button
                  type="button"
                  onClick={() => {
                    setShowForgot(true)
                    setForgotStep(1)
                    setForgotMsg('')
                    setForgotError('')
                    setResetCode('')
                    setNewPassword('')
                    setConfirmPassword('')
                  }}
                  className="text-[11px] font-semibold text-emerald-700 hover:text-emerald-800 hover:underline flex items-center gap-1"
                >
                  <KeyRound className="w-3 h-3" /> Lupa kata sandi?
                </button>
              </div>
              <div className="relative">
                <input
                  type={showPass ? 'text' : 'password'}
                  required
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                  onKeyUp={handleKeyCheck}
                  onKeyDown={handleKeyCheck}
                  className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 text-xs text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-500/30 focus:border-emerald-600 transition-all pr-10"
                  placeholder="Masukkan kata sandi"
                />
                <button
                  type="button"
                  onClick={() => setShowPass(!showPass)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-800"
                  title={showPass ? 'Sembunyikan kata sandi' : 'Lihat kata sandi'}
                >
                  {showPass ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>

              {capsLockOn && (
                <div className="mt-1.5 flex items-center gap-1.5 text-[11px] font-semibold text-amber-700 bg-amber-50 border border-amber-200 px-2.5 py-1.5 rounded-lg">
                  <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                  <span>Caps Lock sedang aktif — periksa huruf besar/kecil kata sandi Anda.</span>
                </div>
              )}
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full justify-center py-3 rounded-xl text-xs tracking-wider uppercase font-bold bg-emerald-600 hover:bg-emerald-700 text-white shadow-md shadow-emerald-600/20 disabled:opacity-50 transition-all flex items-center gap-2"
            >
              {loading ? (
                'Sedang Masuk...'
              ) : (
                <>
                  <span>Masuk ke Dashboard</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </form>

          {/* Opsi Pendaftaran & Akses Tamu Publik */}
          <div className="pt-3 border-t border-slate-200 space-y-2">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => {
                  setShowRegister(true)
                  setRegError('')
                }}
                className="flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl border border-emerald-600 text-emerald-700 hover:bg-emerald-50 text-xs font-bold transition-colors"
              >
                <UserPlus className="w-3.5 h-3.5" />
                <span>Daftar Akun Baru</span>
              </button>

              <button
                type="button"
                onClick={handleGuestLogin}
                disabled={loading}
                className="flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl border border-slate-300 bg-slate-50 text-slate-700 hover:bg-slate-100 text-xs font-bold transition-colors"
              >
                <Users className="w-3.5 h-3.5" />
                <span>Masuk sebagai Tamu</span>
              </button>
            </div>
            <p className="text-[11px] text-slate-600 text-center">
              Pendaftaran mandiri tersedia untuk <strong>Masyarakat Umum</strong> &amp; <strong>Pedagang dan Pengusaha</strong>.
            </p>
          </div>

          <p className="text-[11px] text-slate-600 text-center">
            Koneksi Terenkripsi &amp; Aman untuk Seluruh Pengguna
          </p>
        </div>
      </div>

      {/* Modal Lupa Kata Sandi (OTP 6 Digit via Email) */}
      {showForgot && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-sm w-full p-6 shadow-xl border border-slate-200 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <KeyRound className="w-4 h-4 text-emerald-600" /> Pemulihan Kata Sandi
              </h3>
              <button onClick={() => setShowForgot(false)} className="text-slate-500 hover:text-slate-800">
                <X className="w-4 h-4" />
              </button>
            </div>

            {forgotError && (
              <div className="p-2.5 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-700 font-medium">
                {forgotError}
              </div>
            )}

            {forgotStep === 1 && (
              <form
                onSubmit={async (e) => {
                  e.preventDefault()
                  setForgotError('')
                  setForgotLoading(true)
                  try {
                    const res = await authApi.forgotPassword(forgotIdentifier)
                    setForgotMsg(res.data.pesan)
                    setForgotStep(2)
                  } catch (err) {
                    setForgotError(err.response?.data?.detail || 'Gagal mengirim permintaan reset.')
                  } finally {
                    setForgotLoading(false)
                  }
                }}
                className="space-y-3"
              >
                <p className="text-xs text-slate-600 leading-relaxed">
                  Masukkan <strong>username</strong> atau <strong>email</strong> akun Anda. Jika akun terdaftar, kode verifikasi 6 digit akan dikirimkan ke email yang terdaftar pada akun tersebut (berlaku 10 menit).
                </p>
                <input
                  type="text"
                  required
                  value={forgotIdentifier}
                  onChange={(e) => setForgotIdentifier(e.target.value)}
                  placeholder="Username atau email terdaftar"
                  className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900"
                />
                <button
                  type="submit"
                  disabled={forgotLoading}
                  className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold disabled:opacity-50"
                >
                  {forgotLoading ? 'Mengirim Kode...' : 'Kirim Kode Verifikasi'}
                </button>
                <p className="text-[11px] text-slate-500 text-center">
                  Akun internal tanpa email dapat direset oleh Admin Pemerintah Daerah.
                </p>
              </form>
            )}

            {forgotStep === 2 && (
              <form
                onSubmit={async (e) => {
                  e.preventDefault()
                  setForgotError('')
                  if (newPassword !== confirmPassword) {
                    setForgotError('Konfirmasi kata sandi baru tidak cocok.')
                    return
                  }
                  setForgotLoading(true)
                  try {
                    await authApi.resetPassword(forgotIdentifier, resetCode, newPassword)
                    setForgotStep(3)
                  } catch (err) {
                    setForgotError(err.response?.data?.detail || 'Kode verifikasi tidak valid.')
                  } finally {
                    setForgotLoading(false)
                  }
                }}
                className="space-y-3"
              >
                <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-800">
                  {forgotMsg}
                </div>
                <div>
                  <label className="text-[11px] font-bold text-slate-700 block mb-1">Kode Verifikasi (6 Digit)</label>
                  <input
                    type="text"
                    required
                    maxLength={6}
                    value={resetCode}
                    onChange={(e) => setResetCode(e.target.value.replace(/\D/g, ''))}
                    placeholder="6 digit kode dari email"
                    className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900 font-mono tracking-widest"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-slate-700 block mb-1">Kata Sandi Baru</label>
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    placeholder="Minimal 6 karakter"
                    className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900"
                  />
                </div>
                <div>
                  <label className="text-[11px] font-bold text-slate-700 block mb-1">Ulangi Kata Sandi Baru</label>
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    placeholder="Ketik ulang kata sandi baru"
                    className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900"
                  />
                </div>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      setForgotStep(1)
                      setForgotError('')
                    }}
                    className="px-3 py-2.5 rounded-xl border border-slate-300 text-xs font-bold text-slate-700"
                  >
                    Kembali
                  </button>
                  <button
                    type="submit"
                    disabled={forgotLoading}
                    className="flex-1 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold disabled:opacity-50"
                  >
                    {forgotLoading ? 'Memproses...' : 'Reset Kata Sandi'}
                  </button>
                </div>
              </form>
            )}

            {forgotStep === 3 && (
              <div className="space-y-3">
                <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 font-medium">
                  Kata sandi berhasil diperbarui. Silakan masuk menggunakan kata sandi baru Anda.
                </div>
                <button
                  type="button"
                  onClick={() => setShowForgot(false)}
                  className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold"
                >
                  Tutup &amp; Masuk
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Modal Daftar Akun Baru (Masyarakat Umum & Pelaku Usaha Pangan) */}
      {showRegister && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl border border-slate-200 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <UserPlus className="w-4 h-4 text-emerald-600" /> Daftar Akun Publik
              </h3>
              <button onClick={() => setShowRegister(false)} className="text-slate-500 hover:text-slate-800">
                <X className="w-4 h-4" />
              </button>
            </div>

            {regError && (
              <div className="p-2.5 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-700">
                {regError}
              </div>
            )}

            <form onSubmit={handleRegisterSubmit} className="space-y-3">
              <div>
                <label className="text-[11px] font-bold text-slate-700 block mb-1">Peran Pengguna</label>
                <select
                  value={regForm.user_type}
                  onChange={(e) => setRegForm({ ...regForm, user_type: e.target.value })}
                  className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900"
                >
                  <option value="masyarakat_umum">Masyarakat Umum</option>
                  <option value="pelaku_usaha">Pedagang dan Pengusaha</option>
                </select>
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-700 block mb-1">Username</label>
                <input
                  type="text"
                  required
                  minLength={3}
                  value={regForm.username}
                  onChange={(e) => setRegForm({ ...regForm, username: e.target.value })}
                  placeholder="Minimal 3 karakter"
                  className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900"
                />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-700 block mb-1">Email</label>
                <input
                  type="email"
                  required
                  value={regForm.email}
                  onChange={(e) => setRegForm({ ...regForm, email: e.target.value })}
                  placeholder="nama@email.com"
                  className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900"
                />
              </div>
              <div>
                <label className="text-[11px] font-bold text-slate-700 block mb-1">Kata Sandi</label>
                <input
                  type="password"
                  required
                  minLength={6}
                  value={regForm.password}
                  onChange={(e) => setRegForm({ ...regForm, password: e.target.value })}
                  placeholder="Minimal 6 karakter"
                  className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900"
                />
              </div>
              <button
                type="submit"
                disabled={regLoading}
                className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold disabled:opacity-50"
              >
                {regLoading ? 'Mendaftarkan...' : 'Daftar & Masuk Sekarang'}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
