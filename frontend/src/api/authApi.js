import api from './axiosInstance'

export const authApi = {
  login: (username, password) =>
    api.post('/api/auth/login', { username, password }),

  register: (payload) =>
    api.post('/api/auth/register', payload),

  changePassword: (old_password, new_password) =>
    api.post('/api/auth/change-password', { old_password, new_password }),

  getMe: () => api.get('/api/auth/me'),
}
