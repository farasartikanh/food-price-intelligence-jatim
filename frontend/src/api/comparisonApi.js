import api from './axiosInstance'

export const comparisonApi = {
  compareProvinces: (params) => api.get('/api/comparisons/provinces', { params }),
  compareCommodities: (params) => {
    const sp = new URLSearchParams()
    if (params?.wilayah) sp.append('wilayah', params.wilayah)
    if (params?.rentang_hari) sp.append('rentang_hari', String(params.rentang_hari))
    if (Array.isArray(params?.komoditas_list)) {
      params.komoditas_list.forEach((k) => sp.append('komoditas_list', k))
    }
    return api.get('/api/comparisons/commodities', { params: sp })
  },
  compareNational: (params) => api.get('/api/comparisons/national', { params }),
  compareYearly: (params) => api.get('/api/comparisons/yearly', { params }),
}
