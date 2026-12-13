import api from './axiosInstance'

export const dashboardApi = {
  getSummary: (wilayah = 'Jawa Tengah') =>
    api.get('/api/dashboard/summary', { params: { wilayah } }),

  getBiStats: (wilayah = 'Jawa Tengah') =>
    api.get('/api/dashboard/bi-stats', { params: { wilayah } }),

  getPriceTrend: (wilayah, komoditas, hari = 30) =>
    api.get('/api/dashboard/price-trend', { params: { wilayah, komoditas, hari } }),

  getEarlyWarnings: (wilayah = 'Jawa Tengah') =>
    api.get('/api/dashboard/early-warnings', { params: { wilayah } }),
}

export const metadataApi = {
  getProvinces: () => api.get('/api/metadata/provinces'),
  getCommodities: () => api.get('/api/metadata/commodities'),
  getDateRange: () => api.get('/api/metadata/date-range'),
  getDataStatus: () => api.get('/api/metadata/data-status'),
}
