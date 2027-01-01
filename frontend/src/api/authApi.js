import api from './axiosInstance'

export const authApi = {
  login: (username, password) =>
    api.post('/api/auth/login', { username, password }),

  guestLogin: () =>
    api.post('/api/auth/guest'),

  register: (payload) =>
    api.post('/api/auth/register', payload),

  forgotPassword: (identifier) =>
    api.post('/api/auth/forgot-password', { identifier }),

  resetPassword: (identifier, kode, new_password) =>
    api.post('/api/auth/reset-password', { identifier, kode, new_password }),

  changePassword: (old_password, new_password) =>
    api.post('/api/auth/change-password', { old_password, new_password }),

  getMe: () => api.get('/api/auth/me'),
}
