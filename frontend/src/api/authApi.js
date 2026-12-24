import api from './axiosInstance'

export const authApi = {
  login: (username, password) =>
    api.post('/api/auth/login', { username, password }),

  register: (payload) =>
    api.post('/api/auth/register', payload),

  forgotPassword: (email) =>
    api.post('/api/auth/forgot-password', { email }),

  resetPassword: (email, kode, new_password) =>
    api.post('/api/auth/reset-password', { email, kode, new_password }),

  changePassword: (old_password, new_password) =>
    api.post('/api/auth/change-password', { old_password, new_password }),

  getMe: () => api.get('/api/auth/me'),
}
