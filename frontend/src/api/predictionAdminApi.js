import api from './axiosInstance'

export const predictionApi = {
  getPredictionComparison: (params) => api.get('/api/predictions/compare', { params }),
  getModelMetrics: (params) => api.get('/api/predictions/metrics', { params }),
  getMultiStepForecast: (params) => api.get('/api/predictions/forecast-multi-step', { params }),
}

export const adminApi = {
  importPricesCsv: (formData) => api.post('/api/admin/import/prices', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  getImportHistory: (limit = 20) => api.get('/api/admin/import/history', { params: { limit } }),
  getUsers: () => api.get('/api/admin/users'),
  createUser: (data) => api.post('/api/admin/users', data),
  toggleUserStatus: (userId) => api.patch(`/api/admin/users/${userId}/toggle-status`),
  resetUserPassword: (userId) => api.post(`/api/admin/users/${userId}/reset-password`),
  getEarlyWarningSetting: () => api.get('/api/admin/settings/early-warning'),
  updateEarlyWarningSetting: (data) => api.put('/api/admin/settings/early-warning', data),
}
