import api from './axiosInstance'

export const authApi = {
  login: (username, password) =>
    api.post('/api/auth/login', { username, password }),

  register: (payload) =>
    api.post('/api/auth/register', payload),

  getMe: () => api.get('/api/auth/me'),
}
