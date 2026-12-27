import { useState, useEffect } from 'react'
import { adminApi } from '../../api/predictionAdminApi'
import { USER_TYPES } from '../../constants'
import LoadingSpinner from '../../components/common/LoadingSpinner'
import {
  Users, UserPlus, Shield, CheckCircle, XCircle,
  AlertCircle, RefreshCw, Lock, Mail, User as UserIcon
} from 'lucide-react'
import clsx from 'clsx'

export default function AdminUsersPage() {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({
    username: '',
    email: '',
    password: '',
    role: 'user',
    user_type: 'analis_peneliti',
  })
  const [errorMsg, setErrorMsg] = useState('')
  const [successMsg, setSuccessMsg] = useState('')
  const [resetResult, setResetResult] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  const fetchUsers = async () => {
    setLoading(true)
    try {
      const res = await adminApi.getUsers()
      setUsers(res.data?.data || [])
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchUsers()
  }, [])

  const handleToggleStatus = async (userId) => {
    try {
      await adminApi.toggleUserStatus(userId)
      fetchUsers()
    } catch (err) {
      alert(err.response?.data?.detail || 'Gagal mengubah status pengguna.')
    }
  }

  const handleResetPassword = async (user) => {
    if (!window.confirm(`Reset kata sandi untuk akun "${user.username}" menjadi kata sandi sementara?`)) return
    try {
      const res = await adminApi.resetUserPassword(user.id)
      setResetResult(res.data)
    } catch (err) {
      alert(err.response?.data?.detail || 'Gagal mereset kata sandi pengguna.')
    }
  }

  const handleCreateUser = async (e) => {
    e.preventDefault()
    setErrorMsg('')
    setSuccessMsg('')
    setSubmitting(true)

    try {
      await adminApi.createUser({
        ...form,
        role: form.user_type === 'pemerintah_daerah' ? 'admin' : 'user'
      })
      setSuccessMsg('Pengguna berhasil ditambahkan.')
      setShowModal(false)
      setForm({ username: '', email: '', password: '', role: 'user', user_type: 'analis_peneliti' })
      fetchUsers()
    } catch (err) {
      setErrorMsg(err.response?.data?.detail || 'Gagal membuat pengguna baru.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Header */}
      <div className="card flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
            <Users className="w-5 h-5 text-primary-600" />
            Manajemen Akun Pengguna
          </h1>
          <p className="text-xs text-gray-500 mt-1">
            Kelola hak akses untuk Pemerintah Daerah (pengelola) dan pengguna umum (analis, pelaku usaha, masyarakat)
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="btn-primary text-xs shadow-sm"
        >
          <UserPlus className="w-4 h-4" />
          Tambah Pengguna Baru
        </button>
      </div>

      {successMsg && (
        <div className="p-3 bg-green-50 border border-green-200 text-green-700 text-xs rounded-xl flex items-center gap-2">
          <CheckCircle className="w-4 h-4 shrink-0" />
          <span>{successMsg}</span>
        </div>
      )}

      {resetResult && (
        <div className="p-4 rounded-xl bg-amber-50 border border-amber-300 text-amber-900 text-xs flex items-center justify-between gap-4">
          <div>
            <p className="font-bold">Kata sandi sementara untuk akun "{resetResult.username}" berhasil dibuat:</p>
            <p className="mt-1 font-mono text-sm font-black bg-white px-2.5 py-1 rounded border border-amber-200 inline-block">
              {resetResult.temporary_password}
            </p>
            <p className="mt-1 text-[11px] text-amber-800">Berikan sandi sementara ini kepada pengguna dan sarankan segera menggantinya setelah login.</p>
          </div>
          <button onClick={() => setResetResult(null)} className="text-xs font-bold px-2 py-1 rounded hover:bg-amber-100">
            Tutup
          </button>
        </div>
      )}

      {/* Tabel Pengguna */}
      <div className="card">
        {loading ? (
          <LoadingSpinner text="Memuat daftar pengguna..." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-gray-100 bg-gray-50 text-gray-600 font-semibold">
                  <th className="py-3 px-3">Username</th>
                  <th className="py-3 px-3">Email</th>
                  <th className="py-3 px-3">Tipe Pengguna</th>
                  <th className="py-3 px-3">Peran Akses</th>
                  <th className="py-3 px-3">Status</th>
                  <th className="py-3 px-3 text-right">Aksi</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {users.map(u => {
                  const typeCfg = USER_TYPES[u.user_type] || USER_TYPES.masyarakat_umum
                  return (
                    <tr key={u.id} className="hover:bg-gray-50">
                      <td className="py-3 px-3 font-semibold text-gray-900">{u.username}</td>
                      <td className="py-3 px-3 text-gray-500">{u.email}</td>
                      <td className="py-3 px-3">
                        <span className={clsx('inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium', typeCfg.badge)}>
                          <span>{typeCfg.icon}</span>
                          {typeCfg.label}
                        </span>
                      </td>
                      <td className="py-3 px-3">
                        <span className={clsx(
                          'text-[10px] font-bold px-2 py-0.5 rounded uppercase',
                          u.role === 'admin' ? 'bg-purple-100 text-purple-700' : 'bg-gray-100 text-gray-600'
                        )}>
                          {u.role === 'admin' ? 'Administrator' : 'Pengguna Biasa'}
                        </span>
                      </td>
                      <td className="py-3 px-3">
                        <span className={clsx(
                          'inline-flex items-center gap-1 text-[11px] font-medium',
                          u.is_active ? 'text-green-600' : 'text-gray-400'
                        )}>
                          {u.is_active ? <CheckCircle className="w-3.5 h-3.5" /> : <XCircle className="w-3.5 h-3.5" />}
                          {u.is_active ? 'Aktif' : 'Nonaktif'}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-right space-x-2">
                        <button
                          onClick={() => handleResetPassword(u)}
                          className="text-xs font-medium px-3 py-1 rounded-lg border border-amber-300 text-amber-700 hover:bg-amber-50 transition-colors"
                        >
                          Reset Sandi
                        </button>
                        <button
                          onClick={() => handleToggleStatus(u.id)}
                          className={clsx(
                            'text-xs font-medium px-3 py-1 rounded-lg border transition-colors',
                            u.is_active
                              ? 'border-red-200 text-red-600 hover:bg-red-50'
                              : 'border-green-200 text-green-600 hover:bg-green-50'
                          )}
                        >
                          {u.is_active ? 'Nonaktifkan' : 'Aktifkan'}
                        </button>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal Tambah Pengguna */}
      {showModal && (
        <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 space-y-4 shadow-xl">
            <h2 className="text-lg font-bold text-gray-900">Tambah Akun Pengguna</h2>

            {errorMsg && (
              <div className="p-3 bg-red-50 text-red-700 text-xs rounded-xl flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{errorMsg}</span>
              </div>
            )}

            <form onSubmit={handleCreateUser} className="space-y-3">
              <div>
                <label className="label-text">Username</label>
                <input
                  type="text"
                  required
                  value={form.username}
                  onChange={e => setForm({ ...form, username: e.target.value })}
                  className="input-field mt-1"
                  placeholder="cth: dinas_pangan"
                />
              </div>

              <div>
                <label className="label-text">Email</label>
                <input
                  type="email"
                  required
                  value={form.email}
                  onChange={e => setForm({ ...form, email: e.target.value })}
                  className="input-field mt-1"
                  placeholder="cth: user@jatengprov.go.id"
                />
              </div>

              <div>
                <label className="label-text">Password</label>
                <input
                  type="password"
                  required
                  value={form.password}
                  onChange={e => setForm({ ...form, password: e.target.value })}
                  className="input-field mt-1"
                  placeholder="Minimal 6 karakter"
                />
              </div>

              <div>
                <label className="label-text">Tipe Pengguna & Hak Akses</label>
                <select
                  value={form.user_type}
                  onChange={e => setForm({ ...form, user_type: e.target.value })}
                  className="input-field mt-1"
                >
                  <option value="pemerintah_daerah">🏛️ Pemerintah Daerah (Administrator/Kelola)</option>
                  <option value="analis_peneliti">🔬 Analis & Peneliti (Pengguna Biasa)</option>
                  <option value="pelaku_usaha">🏪 Pelaku Usaha Pangan (Pengguna Biasa)</option>
                  <option value="masyarakat_umum">👥 Masyarakat Umum (Pengguna Biasa)</option>
                </select>
              </div>

              <div className="flex justify-end gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="btn-secondary text-xs"
                >
                  Batal
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="btn-primary text-xs"
                >
                  {submitting ? 'Menyimpan...' : 'Simpan Pengguna'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
