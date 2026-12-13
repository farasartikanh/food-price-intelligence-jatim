import api from './axiosInstance'

export const historicalApi = {
  getHistoricalData: (params) => api.get('/api/prices/historical', { params }),
  getExportUrl: (params) => {
    const query = new URLSearchParams(params).toString()
    const token = localStorage.getItem('access_token')
    return `/api/prices/export?${query}`
  },
  downloadCsv: async (params, filename = 'data_harga.csv') => {
    const response = await api.get('/api/prices/export', {
      params,
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
  }
}
