import api from './axiosInstance'

export const authApi = {
  login: (username, password) =>
    api.post('/api/auth/login', { username, password }),

  register: (payload) =>
    api.post('/api/auth/register', payload),

  forgotPassword: (identifier) =>
    api.post('/api/auth/forgot-password', { identifier }),

  resetPassword: (reset_token, new_password) =>
    api.post('/api/auth/reset-password', { reset_token, new_password }),

  getMe: () => api.get('/api/auth/me'),
}
